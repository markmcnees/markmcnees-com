/* Visitor counts for markmcnees.com (Google Analytics 4). Explained at /privacy/.
   No advertising cookies. No analytics cookies in Europe, the UK or Switzerland.
   Turn counting off in this browser: open any page with ?visits=off (on again: ?visits=on). */
(function () {
  var ID = 'G-ZBNR13HFT1';
  var KEY = 'mm-visits';
  var host = location.hostname;
  if (host !== 'markmcnees.com' && host !== 'www.markmcnees.com') return;

  var off = false;
  try {
    var m = /[?&]visits=(on|off)(?:&|$)/.exec(location.search);
    if (m) localStorage.setItem(KEY, m[1]);
    off = localStorage.getItem(KEY) === 'off';
  } catch (e) {}
  if (off) return;

  window.dataLayer = window.dataLayer || [];
  function gtag() { window.dataLayer.push(arguments); }
  window.gtag = window.gtag || gtag;

  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
    analytics_storage: 'denied',
    region: ['AT','BE','BG','HR','CY','CZ','DK','EE','FI','FR','DE','GR','HU','IE','IT','LV','LT','LU',
             'MT','NL','PL','PT','RO','SK','SI','ES','SE','IS','LI','NO','GB','CH']
  });
  gtag('consent', 'default', {
    ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied',
    analytics_storage: 'granted'
  });
  gtag('js', new Date());
  gtag('config', ID, { allow_google_signals: false, allow_ad_personalization_signals: false });

  var s = document.createElement('script');
  s.async = true;
  s.src = 'https://www.googletagmanager.com/gtag/js?id=' + ID;
  document.head.appendChild(s);
})();
