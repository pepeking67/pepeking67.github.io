const test = require('node:test');
const assert = require('node:assert/strict');
const {getNoteNavigation} = require('../scripts/note_navigation.cjs');
const {compareNotes} = require('../src/note-order.js');
const paper = (slug, title, topic = 'RL') => ({slug, title, topic, category: 'Paper Reviews'});

test('title ordering compares numbers naturally and ignores case', () => {
  const notes = [paper('ten', 'RL_10. Ten'), paper('two', 'rl_2. Two'), paper('nine', 'RL_9. Nine')];
  assert.deepEqual([...notes].sort(compareNotes).map(n => n.slug), ['two', 'nine', 'ten']);
});

test('navigation spans all fields in one category and never crosses categories', () => {
  const notes = [
    paper('vla', 'VLA_1. VLA', 'VLA'),
    {slug: 'topology', title: 'Topology', category: 'Mathematics'},
    paper('rl', 'RL_1. RL'),
    {slug: 'analysis', title: 'Analysis', category: 'Mathematics'},
    paper('attention', 'Attention_1. Attention', 'Attention'),
  ];
  const original = structuredClone(notes);
  const {neighbors} = getNoteNavigation(notes);
  assert.equal(neighbors.attention.previous, null);
  assert.equal(neighbors.attention.next.slug, 'rl');
  assert.equal(neighbors.rl.previous.slug, 'attention');
  assert.equal(neighbors.rl.next.slug, 'vla');
  assert.equal(neighbors.vla.next, null);
  assert.equal(neighbors.analysis.next.slug, 'topology');
  assert.equal(neighbors.topology.previous.slug, 'analysis');
  assert.equal(neighbors.analysis.previous, null);
  assert.equal(neighbors.topology.next, null);
  assert.deepEqual(notes, original);
});

test('the fifth note continues to the sixth across a list pagination boundary', () => {
  const notes = Array.from({length: 12}, (_, i) => paper('note-' + (i + 1), 'RL_' + (i + 1) + '. Note')).reverse();
  const {neighbors} = getNoteNavigation(notes);
  assert.equal(neighbors['note-5'].next.slug, 'note-6');
  assert.equal(neighbors['note-6'].previous.slug, 'note-5');
  assert.equal(neighbors['note-10'].next.slug, 'note-11');
  assert.equal(neighbors['note-1'].previous, null);
  assert.equal(neighbors['note-12'].next, null);
});

test('empty and single-note categories have no invented destinations', () => {
  assert.deepEqual(getNoteNavigation([]).orderedSlugs, []);
  const {neighbors} = getNoteNavigation([paper('only', 'Only note')]);
  assert.deepEqual(neighbors.only, {previous: null, next: null});
});

test('the homepage browser helper and build helper share the same order', () => {
  const vm = require('node:vm');
  const source = require('node:fs').readFileSync(require.resolve('../src/note-order.js'), 'utf8');
  const sandbox = {window: {}};
  vm.runInNewContext(source, sandbox);
  const notes = [paper('ten', 'RL_10. Ten'), paper('two', 'RL_2. Two')];
  assert.deepEqual([...notes].sort(sandbox.window.NoteOrder.compareNotes).map(n => n.slug), ['two', 'ten']);
});
