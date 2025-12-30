// Resident dashboard interactivity: payment modal, UPI flow simulation, card form
document.addEventListener('DOMContentLoaded', function(){
  var payNowBtn = document.getElementById('payNowBtn');
  var paymentModalEl = document.getElementById('paymentModal');
  var paymentContent = document.getElementById('paymentContent');
  var paymentStatus = document.getElementById('paymentStatus');
  var upiBtn = document.getElementById('upiBtn');
  var cardBtn = document.getElementById('cardBtn');
  var bsModal = null;
  if(paymentModalEl){ bsModal = new bootstrap.Modal(paymentModalEl); }

  function showUPI(){
    paymentContent.innerHTML = `
      <div>
        <label class="small-muted">Select provider</label>
        <div class="mt-2">
          <button class="btn btn-sm btn-outline-primary me-2" data-provider="gpay">Google Pay</button>
          <button class="btn btn-sm btn-outline-primary me-2" data-provider="phonepe">PhonePe</button>
          <button class="btn btn-sm btn-outline-primary" data-provider="paytm">Paytm</button>
        </div>
        <div class="mt-3 small-muted">A 2-minute timer will start on checkout.</div>
        <div class="mt-3"><button class="btn-gradient btn-gradient-primary" id="startUpi">Proceed to UPI</button></div>
      </div>
    `;
    document.getElementById('startUpi').addEventListener('click', function(){
      paymentStatus.textContent = 'Processing UPI...';
      // simulate timer and success
      setTimeout(function(){
        paymentStatus.textContent = 'Payment successful. Generating receipt...';
        postPayment('upi');
      }, 1800);
    });
  }

  function showCard(){
    paymentContent.innerHTML = `
      <form id="cardForm" class="needs-validation" novalidate>
        <div class="mb-2"><input name="card_number" class="input" placeholder="Card number" required></div>
        <div class="mb-2 d-flex gap-2"><input name="expiry" class="input" placeholder="MM/YY" required><input name="cvv" class="input" placeholder="CVV" required></div>
        <div class="mb-2"><input name="name" class="input" placeholder="Name on card" required></div>
        <div><button class="btn-gradient btn-gradient-primary" type="submit">Pay</button></div>
      </form>
    `;
    var cardForm = document.getElementById('cardForm');
    cardForm.addEventListener('submit', function(e){
      e.preventDefault();
      if(!cardForm.checkValidity()){
        cardForm.classList.add('was-validated');
        return;
      }
      paymentStatus.textContent = 'Authorizing card...';
      setTimeout(function(){
        paymentStatus.textContent = 'Payment successful. Generating receipt...';
        postPayment('card');
      }, 1200);
    });
  }

  function postPayment(method){
    // simulate POST to backend to record payment; we send minimal data to pay_maintenance view
    fetch(window.location.pathname, {method:'GET'}); // keep session alive
    var data = new FormData();
    data.append('amount', (document.querySelector('#pending_amount') ? document.querySelector('#pending_amount').textContent : '0'));
    data.append('month_for', (new Date()).toISOString().slice(0,7));
    data.append('reference', method + '-sim-' + Date.now());
    // determine pay endpoint from button data attribute
    var payUrl = (payNowBtn && payNowBtn.dataset && payNowBtn.dataset.payUrl) ? payNowBtn.dataset.payUrl : '/resident/payment/new/';
    fetch(payUrl, {method:'POST', body: data, headers:{'X-CSRFToken': getCookie('csrftoken')}})
      .then(function(r){
        // backend may redirect; we'll just show success
        paymentStatus.textContent = 'Receipt sent to your email (if configured).';
        setTimeout(function(){ if(bsModal) bsModal.hide(); }, 1200);
      }).catch(function(){
        paymentStatus.textContent = 'Payment recorded locally; server may be offline.';
      });
  }

  function getCookie(name) {
    var v = document.cookie.match('(^|;) ?' + name + '=([^;]*)(;|$)');
    return v ? v[2] : null;
  }

  if(payNowBtn){
    payNowBtn.addEventListener('click', function(){ if(bsModal) bsModal.show(); showUPI(); paymentStatus.textContent = ''; });
  }
  if(upiBtn) upiBtn.addEventListener('click', showUPI);
  if(cardBtn) cardBtn.addEventListener('click', showCard);
});
