/* Loads a real photo for every trip straight from Wikimedia Commons, in the visitor's browser.
   Used for any cover that has no uploaded photo, or whose photo link is broken.
   Uploaded photos (Admin > Edit package) always win over this. */
(function () {
  var API = "https://commons.wikimedia.org/w/api.php?action=query&format=json&origin=*&generator=search" +
    "&gsrnamespace=6&gsrlimit=10&prop=imageinfo&iiprop=url|mime|size&iiurlwidth=1100&gsrsearch=";
  var cache = {}, ok = true;
  try { cache = JSON.parse(localStorage.getItem("pt_photos") || "{}"); } catch (e) { ok = false; }

  function find(q) {
    if (cache[q]) return Promise.resolve(cache[q]);
    return fetch(API + encodeURIComponent(q + " filetype:bitmap")).then(function (r) { return r.json(); }).then(function (d) {
      var pages = Object.values((d.query || {}).pages || {}).sort(function (a, b) { return a.index - b.index; });
      for (var i = 0; i < pages.length; i++) {
        var ii = (pages[i].imageinfo || [{}])[0];
        if (ii.mime === "image/jpeg" && ii.width >= 900 && ii.width > ii.height * 1.15) {
          cache[q] = ii.thumburl || ii.url;
          try { localStorage.setItem("pt_photos", JSON.stringify(cache)); } catch (e) {}
          return cache[q];
        }
      }
      return null;
    });
  }

  function apply(img, q) {
    find(q).then(function (url) { if (url) { img.src = url; img.style.display = ""; } }).catch(function () {});
  }

  document.querySelectorAll(".cover[data-q]").forEach(function (box) {
    var q = box.getAttribute("data-q").split("|"), img = box.querySelector("img");
    var i = 0;
    function next() {
      if (i >= q.length) return;
      var term = q[i++];
      find(term).then(function (url) {
        if (!url) return next();
        if (!img) { img = document.createElement("img"); img.alt = box.getAttribute("data-alt") || ""; img.referrerPolicy = "no-referrer"; box.insertBefore(img, box.firstChild); }
        img.src = url;
        var svg = box.querySelector("svg"); if (svg) svg.style.display = "none";
      }).catch(function () { next(); });
    }
    if (img) { img.addEventListener("error", next); } else { next(); }
  });
})();
