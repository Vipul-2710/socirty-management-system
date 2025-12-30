document.addEventListener('DOMContentLoaded', function(){
  // Tab switching
  document.querySelectorAll('.admin-tab').forEach(function(btn){
    btn.addEventListener('click', function(){
      document.querySelectorAll('.admin-tab').forEach(b=>b.classList.remove('active'));
      btn.classList.add('active');
      const target = btn.getAttribute('data-target');
      document.querySelectorAll('.admin-section').forEach(function(sec){
        sec.style.display = ("#"+sec.id) === target ? 'block' : 'none';
      });
    });
  });

  // Simple client-side filtering for members
  function matchesText(cellText, query){
    return cellText.toLowerCase().indexOf(query) !== -1;
  }

  function applyMemberFilters(){
    const nameQ = document.getElementById('filterName').value.trim().toLowerCase();
    const flatQ = document.getElementById('filterFlat').value.trim().toLowerCase();
    const phoneQ = document.getElementById('filterPhone').value.trim().toLowerCase();
    const emailQ = document.getElementById('filterEmail').value.trim().toLowerCase();
    const roleQ = document.getElementById('filterRole').value.trim().toLowerCase();
    const rows = document.querySelectorAll('#membersTable tbody tr');
    rows.forEach(function(r){
      // skip empty-message rows
      if(r.querySelector('.col-name') === null){ r.style.display=''; return; }
      const name = r.querySelector('.col-name').textContent.trim().toLowerCase();
      const flat = r.querySelector('.col-flat').textContent.trim().toLowerCase();
      const phone = r.querySelector('.col-phone').textContent.trim().toLowerCase();
      const email = r.querySelector('.col-email').textContent.trim().toLowerCase();
      const role = r.querySelector('.col-role').textContent.trim().toLowerCase();
      const ok = (!nameQ || matchesText(name, nameQ)) && (!flatQ || matchesText(flat, flatQ)) && (!phoneQ || matchesText(phone, phoneQ)) && (!emailQ || matchesText(email, emailQ)) && (!roleQ || role.indexOf(roleQ) !== -1);
      r.style.display = ok ? '' : 'none';
    });
  }

  ['filterName','filterFlat','filterPhone','filterEmail','filterRole'].forEach(function(id){
    const el = document.getElementById(id);
    if(!el) return;
    el.addEventListener('input', applyMemberFilters);
  });

});
