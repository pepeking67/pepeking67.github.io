const {compareNotes} = require('../src/note-order.js');

function getNoteNavigation(notes) {
  const ordered = [...notes].sort(compareNotes);
  const groups = new Map();
  for (const note of ordered) {
    if (!groups.has(note.category)) groups.set(note.category, []);
    groups.get(note.category).push(note);
  }
  const neighbors = Object.create(null);
  const destination = note => note ? {slug: note.slug, title: note.title} : null;
  for (const group of groups.values()) {
    group.forEach((note, index) => {
      neighbors[note.slug] = {
        previous: destination(group[index - 1]),
        next: destination(group[index + 1]),
      };
    });
  }
  return {orderedSlugs: ordered.map(note => note.slug), neighbors};
}

module.exports = {getNoteNavigation};
if (require.main === module) {
  const input = require('node:fs').readFileSync(0, 'utf8');
  process.stdout.write(JSON.stringify(getNoteNavigation(JSON.parse(input))));
}
