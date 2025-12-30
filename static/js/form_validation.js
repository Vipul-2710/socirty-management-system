// Simple progressive enhancement: client-side validation for forms with .needs-validation
(function(){
  'use strict';
  document.addEventListener('DOMContentLoaded', function(){
    var forms = document.querySelectorAll('.needs-validation');
    Array.prototype.slice.call(forms).forEach(function(form){
      form.addEventListener('submit', function(event){
        if(!form.checkValidity()){
          event.preventDefault();
          event.stopPropagation();
          form.classList.add('was-validated');
          // scroll to first invalid control
          var invalid = form.querySelector(':invalid');
          if(invalid && typeof invalid.scrollIntoView === 'function'){
            invalid.scrollIntoView({behavior:'smooth', block:'center'});
          }
        }
      }, false);
    });
  });
})();
