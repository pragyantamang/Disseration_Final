// static/js/register.js

document.addEventListener('DOMContentLoaded', function () {
    const password1 = document.getElementById('password1');
    const password2 = document.getElementById('password2');
    const toggle = document.getElementById('toggle-passwords');

    if (toggle && password1 && password2) {
        toggle.addEventListener('change', function () {
            const type = toggle.checked ? 'text' : 'password';
            password1.type = type;
            password2.type = type;
        });
    }
});