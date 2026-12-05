(function () {
  var d = new Date(), q = new URLSearchParams(location.search).get("holiday"), m = d.getUTCMonth();
  var on = m === 11 || (m === 0 && d.getUTCDate() <= 6);
  if (q === "1") on = true;
  if (q === "0") on = false;
  if (!on) return;
  document.documentElement.classList.add("holiday");
  var links = document.querySelectorAll(".holi");
  for (var i = 0; i < links.length; i++) links[i].hidden = false;
})();
