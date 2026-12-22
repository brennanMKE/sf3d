// Switches for the whole site. ?club=1 or ?club=0 in the address overrides one for a single visit.
window.FLAGS = { club: false };   // true: visitors to the main page get the neon club (cyberdalia/)
{ const q = new URLSearchParams(location.search), club = q.has('club') ? q.get('club') !== '0' : FLAGS.club;
  if (club && !q.has('look') && !q.has('preview')) location.replace('cyberdalia/index.html'); }
