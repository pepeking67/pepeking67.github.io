/* Shared by the homepage and the static note-navigation builder. */
(function (root) {
  'use strict';
  const titleOrder = new Intl.Collator('en', {numeric: true, sensitivity: 'base'});
  const compareTitles = titleOrder.compare;
  const compareNotes = (a, b) => compareTitles(a.title, b.title);
  const api = {compareTitles, compareNotes};
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.NoteOrder = api;
})(typeof window === 'undefined' ? {} : window);
