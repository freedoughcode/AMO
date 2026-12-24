const loginForm = document.querySelector('[data-login-form]');

if (loginForm) {
  loginForm.addEventListener('submit', (event) => {
    event.preventDefault();
    const status = document.querySelector('[data-login-status]');
    status.textContent = 'Inloggen is nog niet gekoppeld. Er zijn geen gegevens verzonden.';
    status.focus();
  });
}
