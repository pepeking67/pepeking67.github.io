"""Presentation-only equation references, enabled after reviewing a note's prose."""
from html.parser import HTMLParser
import html
import re
from urllib.parse import urlparse, unquote
import posixpath


def protect_notion_math(source, stash):
    """Keep inner $math$ in TeX text groups inside the outer inline equation."""
    output = []
    cursor = 0
    while cursor < len(source):
        start = source.find('$', cursor)
        if start < 0:
            output.append(source[cursor:])
            break
        output.append(source[cursor:start])
        display = source.startswith('$$', start)
        delimiter = '$$' if display else '$'
        end = start + len(delimiter)
        depth = 0
        while end < len(source):
            char = source[end]
            if char == '\\':
                end += 2
                continue
            if not display:
                if char == '{': depth += 1
                elif char == '}': depth -= 1
            if source.startswith(delimiter, end) and (display or depth == 0):
                break
            end += 1
        if end >= len(source):
            raise ValueError('Unclosed math delimiter in imported Notion content')
        output.append(stash(display, source[start + len(delimiter):end]))
        cursor = end + len(delimiter)
    return ''.join(output)


def equation_id(label):
    return 'equation-' + label.encode('utf-8').hex()


class ReferenceParser(HTMLParser):
    def __init__(self, labels):
        super().__init__(convert_charrefs=False)
        self.labels = set(labels)
        self.stack = []
        self.output = []
        self.count = 0

    def handle_starttag(self, tag, attrs):
        self.output.append(self.get_starttag_text())
        if tag not in {'br', 'img', 'hr', 'input', 'meta', 'link', 'wbr', 'source'}:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.output.append(self.get_starttag_text())

    def handle_endtag(self, tag):
        self.output.append('</' + tag + '>')
        if tag in self.stack:
            self.stack = self.stack[:len(self.stack) - 1 - self.stack[::-1].index(tag)]

    def handle_data(self, data):
        if any(tag in self.stack for tag in (
            'a', 'button', 'code', 'pre', 'script', 'style', 'summary',
            'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
        )):
            self.output.append(data)
            return

        def reference(match):
            label = match.group(1)
            if label not in self.labels:
                return match.group(0)
            self.count += 1
            return ('<button type="button" class="equation-ref" data-equation-ref="' +
                    equation_id(label) + '" aria-haspopup="dialog" aria-expanded="false"' +
                    ' aria-controls="equation-preview" aria-label="Preview equation (' +
                    html.escape(label, quote=True) + ')">' + match.group(0) + '</button>')

        self.output.append(re.sub(r'\(([A-Za-z0-9.]+)\)', reference, data))

    def handle_entityref(self, name):
        self.output.append('&' + name + ';')

    def handle_charref(self, name):
        self.output.append('&#' + name + ';')

    def handle_comment(self, data):
        self.output.append('<!--' + data + '-->')


def link_equation_references(rendered, labels):
    parser = ReferenceParser(labels)
    parser.feed(rendered)
    parser.close()
    return ''.join(parser.output)


def local_note_links(rendered, entries, folder):
    destinations = {}
    for entry in entries:
        source_id = entry.get('sourceId', '').replace('-', '').lower()
        entry_folder = ('experiences' if entry['category'] == 'Experiences' else
                        'courses' if entry['category'] == 'Courses' else 'notes')
        if source_id:
            destinations[source_id] = posixpath.relpath(entry_folder + '/' + entry['slug'] + '.html', folder)

    def replace(match):
        url = html.unescape(match.group(1))
        parsed = urlparse(url)
        if parsed.netloc and not (parsed.hostname in {'app.notion.com', 'www.notion.so', 'notion.so'} or
                                  (parsed.hostname or '').endswith('.notion.site')):
            return match.group(0)
        if not parsed.netloc and not parsed.path.startswith('/p/'):
            return match.group(0)
        path = unquote(parsed.path).replace('-', '').lower()
        ids = re.findall(r'[a-f0-9]{32}', path)
        destination = destinations.get(ids[-1]) if ids else None
        return 'href="' + destination + '"' if destination else match.group(0)

    return re.sub(r'href="([^"]+)"', replace, rendered)
