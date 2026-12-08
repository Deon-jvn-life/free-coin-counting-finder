/* Map and filters. Progressive enhancement: every fact on the map is also in the by-state pages and in the table on the map page. */
(function(){
  document.documentElement.classList.add('js');
  var data=window.COIN_LOCATIONS||[];
  var ACCESS={anyone:'Non-members can use it',members:'Members or customers only',not_stated:'Who can use it: not stated on official page'};
  var COST={free:'Free',free_members:'Free for members',nonmember_fee:'Free for members, fee for non-members',fee:'Fee for everyone',not_stated:'Fee: not stated on official page'};
  function el(tag,attrs,text){var e=document.createElement(tag);if(attrs)for(var k in attrs)e.setAttribute(k,attrs[k]);if(text)e.textContent=text;return e;}
  var mapEl=document.getElementById('map');
  var fState=document.getElementById('f-state'),fAccess=document.getElementById('f-access'),fCost=document.getElementById('f-cost');
  var status=document.getElementById('map-status');
  var rows=document.querySelectorAll('[data-row]');
  var map=null,layer=null;
  if(mapEl && window.L){
    map=L.map(mapEl,{scrollWheelZoom:false,keyboard:true}).setView([37.5,-96],4);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'}).addTo(map);
    layer=L.layerGroup().addTo(map);
    mapEl.setAttribute('role','region');
    mapEl.setAttribute('aria-label','Map of verified coin counting locations. The same information is in the list below the map.');
  }
  function popup(d){
    var box=el('div');
    box.appendChild(el('strong',null,d.name));
    box.appendChild(el('br'));
    box.appendChild(document.createTextNode(d.branch+', '+d.street+', '+d.city+', '+d.state));
    box.appendChild(el('br'));
    box.appendChild(document.createTextNode(ACCESS[d.access]+'. '+COST[d.cost]+'.'));
    box.appendChild(el('br'));
    var a=el('a',{href:d.page},'Details and source');box.appendChild(a);
    return box;
  }
  function matches(d){
    return (!fState||!fState.value||d.state===fState.value)&&(!fAccess||!fAccess.value||d.access===fAccess.value)&&(!fCost||!fCost.value||d.cost===fCost.value||(fCost.value==='free_any'&&(d.cost==='free'||d.cost==='free_members'||d.cost==='nonmember_fee')));
  }
  var markers=data.map(function(d){
    if(!map)return null;
    var m=L.marker([d.lat,d.lon],{title:d.name+', '+d.branch,alt:d.name+', '+d.branch+' (open for details)',keyboard:true});
    m.bindPopup(popup(d));
    return m;
  });
  function apply(){
    var n=0,bounds=[];
    if(layer)layer.clearLayers();
    data.forEach(function(d,i){
      if(matches(d)){n++;if(markers[i]){layer.addLayer(markers[i]);bounds.push([d.lat,d.lon]);}}
    });
    rows.forEach(function(r){
      var d={state:r.getAttribute('data-state'),access:r.getAttribute('data-access'),cost:r.getAttribute('data-cost')};
      r.hidden=!matches(d);
    });
    if(map&&bounds.length){map.fitBounds(bounds,{padding:[30,30],maxZoom:12});}
    if(status)status.textContent=n===0?'No locations match these filters. Try choosing "All".':'Showing '+n+' of '+data.length+' mapped locations.';
    var none=document.getElementById('no-match');if(none)none.hidden=n!==0;
  }
  [fState,fAccess,fCost].forEach(function(f){if(f)f.addEventListener('change',apply);});
  var reset=document.getElementById('f-reset');
  if(reset)reset.addEventListener('click',function(){[fState,fAccess,fCost].forEach(function(f){if(f)f.value='';});apply();});
  if(status||mapEl)apply();
  // Home page: quick filter for the state list
  var q=document.getElementById('state-q');
  if(q){
    var items=document.querySelectorAll('#state-list li');
    q.addEventListener('input',function(){
      var v=q.value.trim().toLowerCase(),shown=0;
      items.forEach(function(li){var ok=!v||li.textContent.toLowerCase().indexOf(v)!==-1;li.hidden=!ok;if(ok)shown++;});
      var s=document.getElementById('state-q-status');if(s)s.textContent=shown+' states shown.';
    });
  }
})();
