/* Carte interactive du Finistère : villes du réseau, recherche, localisation de l'artisan le plus proche. */
(function(){
  "use strict";
  var el=document.getElementById("carte");
  if(!el || typeof L==="undefined") return;
  var data=JSON.parse(document.getElementById("carte-data").textContent);
  var villes=data.villes, services=data.services, tel=data.tel, telIntl=data.telIntl;

  var map=L.map(el,{center:[48.22,-4.12], zoom:9, minZoom:8, maxZoom:15, scrollWheelZoom:false, zoomControl:true,
                     maxBounds:[[47.3,-5.6],[49.1,-2.6]], maxBoundsViscosity:.8});
  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png",{subdomains:"abc", maxZoom:19,
    attribution:'&copy; <a href="https://www.openstreetmap.org/copyright" rel="noopener">OpenStreetMap</a>'}).addTo(map);

  /* Molette active seulement après un clic sur la carte (le défilement de la page n'est pas bloqué) */
  map.on("click focus",function(){ map.scrollWheelZoom.enable(); });
  map.on("mouseout",function(){ map.scrollWheelZoom.disable(); });

  /* Le Finistère mis en valeur, le reste de la France atténué */
  if(window.FINISTERE){
    var world=[[90,-180],[90,180],[-90,180],[-90,-180]];
    var holes=window.FINISTERE.coordinates.map(function(p){ return p[0].map(function(c){ return [c[1],c[0]]; }); });
    L.polygon([world].concat(holes),{stroke:false, fillColor:"#0a2a47", fillOpacity:.38, interactive:false}).addTo(map);
    L.geoJSON(window.FINISTERE,{style:{color:"#1d86d4", weight:2.5, fillColor:"#3fb3ea", fillOpacity:.06}, interactive:false}).addTo(map);
  }

  function icon(main){
    return L.divIcon({className:"cpin"+(main?" cpin-main":""), html:'<span></span>', iconSize:main?[34,42]:[26,32], iconAnchor:main?[17,42]:[13,32], popupAnchor:[0,main?-38:-28]});
  }
  function popup(v){
    var s=services.map(function(x){ return '<a href="/'+x.slug+'-'+v.slug+'/">'+x.court+'</a>'; }).join("");
    return '<div class="cpop"><span class="cpop-k">'+v.secteur+'</span><strong>Plombier '+v.nom+'</strong><small>'+v.cp+'</small>'+
      '<div class="cpop-s">'+s+'</div>'+
      '<div class="cpop-b"><a class="cpop-call" href="tel:'+telIntl+'">Appeler '+tel+'</a><a class="cpop-more" href="/plombier-'+v.slug+'/">Voir la page</a></div></div>';
  }
  var markers={}, list=document.getElementById("carte-list");
  villes.forEach(function(v){
    var m=L.marker([v.lat,v.lon],{icon:icon(v.main), title:"Plombier "+v.nom, riseOnHover:true}).addTo(map).bindPopup(popup(v),{maxWidth:280});
    if(v.main) m.bindTooltip(v.nom,{permanent:true, direction:"right", offset:[12,-20], className:"ctip"});
    markers[v.slug]=m;
  });

  function select(slug){
    var v=villes.filter(function(x){return x.slug===slug;})[0]; if(!v) return;
    map.flyTo([v.lat,v.lon],11,{duration:.8});
    setTimeout(function(){ markers[slug].openPopup(); },820);
    if(list) list.querySelectorAll("[data-ville]").forEach(function(b){ b.classList.toggle("on", b.getAttribute("data-ville")===slug); });
  }
  if(list){
    list.querySelectorAll("[data-ville]").forEach(function(b){
      b.addEventListener("click",function(){ select(b.getAttribute("data-ville")); if(window.innerWidth<900) el.scrollIntoView({behavior:"smooth", block:"center"}); });
    });
  }

  /* Recherche d'une ville */
  var q=document.getElementById("carte-q");
  function norm(s){ return s.toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g,"").replace(/[^a-z0-9]/g,""); }
  if(q && list){
    q.addEventListener("input",function(){
      var t=norm(q.value), groups=list.querySelectorAll(".clist-g");
      list.querySelectorAll("[data-ville]").forEach(function(b){ b.hidden = t && norm(b.textContent+" "+b.getAttribute("data-extra")).indexOf(t)<0; });
      groups.forEach(function(g){ g.hidden = !g.querySelector("[data-ville]:not([hidden])"); });
    });
    q.addEventListener("keydown",function(e){ if(e.key==="Enter"){ e.preventDefault(); var f=list.querySelector("[data-ville]:not([hidden])"); f && select(f.getAttribute("data-ville")); } });
  }

  /* Trouver l'artisan le plus proche */
  var geo=document.getElementById("carte-geo"), msg=document.getElementById("carte-msg");
  if(geo){
    if(!("geolocation" in navigator)){ geo.hidden=true; }
    geo.addEventListener("click",function(){
      msg.textContent="Localisation en cours…";
      navigator.geolocation.getCurrentPosition(function(p){
        var lat=p.coords.latitude, lon=p.coords.longitude, best=null, bd=1e9;
        villes.forEach(function(v){ var d=Math.pow(v.lat-lat,2)+Math.pow((v.lon-lon)*.67,2); if(d<bd){bd=d; best=v;} });
        var km=Math.round(Math.sqrt(bd)*111);
        L.circleMarker([lat,lon],{radius:8, color:"#fff", weight:3, fillColor:"#d8392b", fillOpacity:1}).addTo(map).bindTooltip("Vous êtes ici");
        if(km>90){ msg.innerHTML="Vous semblez être hors du Finistère. Appelez-nous au <a href=\"tel:"+telIntl+"\">"+tel+"</a>."; return; }
        msg.innerHTML="Ville du réseau la plus proche : <strong>"+best.nom+"</strong> (≈ "+km+" km).";
        select(best.slug);
      },function(){ msg.textContent="Localisation refusée ou indisponible : choisissez votre ville dans la liste."; },{timeout:10000, maximumAge:600000});
    });
  }
})();
