(function(){
  "use strict";
  var body=document.body;

  /* Menu mobile */
  var burger=document.getElementById("burger"), drawer=document.getElementById("drawer"), dclose=document.getElementById("drawer-close");
  function openMenu(){ drawer.classList.add("open"); drawer.setAttribute("aria-hidden","false"); body.classList.add("no-scroll"); burger.setAttribute("aria-expanded","true"); }
  function closeMenu(){ drawer.classList.remove("open"); drawer.setAttribute("aria-hidden","true"); body.classList.remove("no-scroll"); burger.setAttribute("aria-expanded","false"); }
  burger && burger.addEventListener("click", openMenu);
  dclose && dclose.addEventListener("click", closeMenu);
  drawer && drawer.addEventListener("click", function(e){ if(e.target===drawer) closeMenu(); });
  drawer && drawer.querySelectorAll("a").forEach(function(a){ a.addEventListener("click", closeMenu); });

  /* Modale devis */
  var modal=document.getElementById("quote-modal"), qclose=document.getElementById("quote-close");
  var label=document.getElementById("quote-service-label"), input=document.getElementById("quote-service-input"), last=null;
  function openModal(s){ last=document.activeElement; label.textContent=s; input.value=s; modal.classList.add("open"); modal.setAttribute("aria-hidden","false"); body.classList.add("no-scroll"); var f=document.getElementById("q-prenom"); f && setTimeout(function(){f.focus();},50); }
  function closeModal(){ modal.classList.remove("open"); modal.setAttribute("aria-hidden","true"); body.classList.remove("no-scroll"); last && last.focus && last.focus(); }
  document.querySelectorAll(".svc-quote").forEach(function(b){ b.addEventListener("click", function(){ openModal(b.getAttribute("data-service")||"Intervention"); }); });
  qclose && qclose.addEventListener("click", closeModal);
  modal && modal.addEventListener("click", function(e){ if(e.target===modal) closeModal(); });
  document.addEventListener("keydown", function(e){ if(e.key!=="Escape") return; if(modal && modal.classList.contains("open")) closeModal(); if(drawer && drawer.classList.contains("open")) closeMenu(); });

  /* Consentement cookies (Consent Mode v2) */
  var KEY="apf29_consent_v1", banner=document.getElementById("cmp-banner");
  function push(){ window.dataLayer=window.dataLayer||[]; window.dataLayer.push(arguments); }
  function apply(c){ push("consent","update",{ad_storage:c.ads?"granted":"denied",ad_user_data:c.ads?"granted":"denied",ad_personalization:c.ads?"granted":"denied",analytics_storage:c.analytics?"granted":"denied"}); }
  function stored(){ try{ return JSON.parse(localStorage.getItem(KEY)); }catch(e){ return null; } }
  function save(c){ try{ localStorage.setItem(KEY, JSON.stringify(c)); }catch(e){} apply(c); banner.classList.remove("open"); }
  if(banner){
    var s=stored(); if(s){ apply(s); } else { banner.classList.add("open"); }
    document.getElementById("cmp-accept").addEventListener("click", function(){ save({analytics:true, ads:true}); });
    document.getElementById("cmp-refuse").addEventListener("click", function(){ save({analytics:false, ads:false}); });
    var m=document.getElementById("cmp-manage"); m && m.addEventListener("click", function(e){ e.preventDefault(); banner.classList.add("open"); });
  }

  /* Formulaires FormSubmit : envoi classique, redirection vers /merci/ */
  document.querySelectorAll('form[action*="formsubmit.co"]').forEach(function(f){
    f.addEventListener("submit", function(){ var b=f.querySelector('button[type="submit"]'); if(b){ b.disabled=true; b.textContent="Envoi en cours…"; } });
  });

  /* Filtres réalisations */
  var chips=document.querySelectorAll(".filters .chip");
  chips.forEach(function(c){ c.addEventListener("click", function(){
    var f=c.getAttribute("data-filter");
    chips.forEach(function(x){ x.classList.toggle("on", x===c); });
    document.querySelectorAll(".ch[data-cat]").forEach(function(card){ card.classList.toggle("hide", f!=="all" && card.getAttribute("data-cat")!==f); });
  }); });

  /* Année */
  var y=document.getElementById("year"); if(y) y.textContent=new Date().getFullYear();

  /* Apparition douce au défilement */
  if("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches){
    var els=document.querySelectorAll(".svc,.timeline li,.gcard,.ch,.zlist li,.em,.zcard,.srow,.rel");
    var io=new IntersectionObserver(function(en){ en.forEach(function(e){ if(e.isIntersecting){ e.target.classList.add("in"); io.unobserve(e.target); } }); },{rootMargin:"0px 0px -40px 0px"});
    els.forEach(function(el){ if(el.getBoundingClientRect().top>window.innerHeight){ el.classList.add("reveal"); io.observe(el); } });
  }
})();

/* Lightbox */
(function(){
  var links=document.querySelectorAll("[data-lightbox]");
  if(!links.length || typeof HTMLDialogElement!=="function") return;
  var d=document.createElement("dialog"); d.className="lightbox";
  d.innerHTML='<button type="button" class="lightbox-close" aria-label="Fermer">&times;</button><img alt=""><p></p>';
  document.body.appendChild(d);
  var img=d.querySelector("img"), cap=d.querySelector("p");
  d.querySelector(".lightbox-close").addEventListener("click", function(){ d.close(); });
  d.addEventListener("click", function(e){ if(e.target===d) d.close(); });
  links.forEach(function(a){ a.addEventListener("click", function(e){ e.preventDefault(); img.src=a.getAttribute("href"); img.alt=a.getAttribute("data-caption")||""; cap.textContent=a.getAttribute("data-caption")||""; d.showModal(); }); });
})();
