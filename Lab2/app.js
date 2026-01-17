
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('./service-worker.js')
            .then(reg => console.log('Service Worker registered'))
            .catch(err => console.log('Service Worker registration failed:', err));
    });
}


const addForm = document.getElementById('add-form');
const passwordList = document.getElementById('password-list');
const generateBtn = document.getElementById('generate-btn');
const generatedPasswordInput = document.getElementById('generated-password');
const lengthInput = document.getElementById('length');
const lengthVal = document.getElementById('length-val');
const copyBtn = document.getElementById('copy-btn');
const togglePasswordBtn = document.getElementById('toggle-password');
const passwordInput = document.getElementById('password');


let passwords = JSON.parse(localStorage.getItem('passwords')) || [];



function savePasswords() {
    localStorage.setItem('passwords', JSON.stringify(passwords));
    renderPasswords();
}

function renderPasswords() {
    passwordList.innerHTML = '';

    if (passwords.length === 0) {
        passwordList.innerHTML = '<p class="empty-state">Нет сохраненных паролей</p>';
        return;
    }

    passwords.forEach((item, index) => {
        const div = document.createElement('div');
        div.className = 'password-item';
        div.innerHTML = `
            <div class="password-info">
                <h3>${escapeHtml(item.url)}</h3>
                <p>${escapeHtml(item.username)}</p>
            </div>
            <div class="password-actions">
                <button class="btn-icon" onclick="copyPassword(${index})" title="Копировать пароль">🔑</button>
                <button class="btn-icon delete-btn" onclick="deletePassword(${index})" title="Удалить">🗑️</button>
            </div>
        `;
        passwordList.appendChild(div);
    });
}

function addPassword(e) {
    e.preventDefault();
    
    const url = document.getElementById('site-url').value;
    const username = document.getElementById('username').value;
    const password = passwordInput.value;

    passwords.push({ url, username, password });
    savePasswords();
    
    addForm.reset();
    alert('Пароль сохранен!');
}

function deletePassword(index) {
    if(confirm('Вы уверены, что хотите удалить этот пароль?')) {
        passwords.splice(index, 1);
        savePasswords();
    }
}

function copyPassword(index) {
    const pwd = passwords[index].password;
    navigator.clipboard.writeText(pwd).then(() => {
        alert('Пароль скопирован в буфер обмена');
    });
}

function generatePassword() {
    const length = parseInt(lengthInput.value);
    const useUpper = document.getElementById('uppercase').checked;
    const useNumbers = document.getElementById('numbers').checked;
    const useSymbols = document.getElementById('symbols').checked;

    const lowerChars = 'abcdefghijklmnopqrstuvwxyz';
    const upperChars = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
    const numberChars = '0123456789';
    const symbolChars = '!@#$%^&*()_+~`|}{[]:;?><,./-=';

    let allChars = lowerChars;
    if (useUpper) allChars += upperChars;
    if (useNumbers) allChars += numberChars;
    if (useSymbols) allChars += symbolChars;

    let password = '';
    for (let i = 0; i < length; i++) {
        const randomIndex = Math.floor(Math.random() * allChars.length);
        password += allChars[randomIndex];
    }

    generatedPasswordInput.value = password;
}

function escapeHtml(text) {
    const map = {
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#039;'
    };
    return text.replace(/[&<>"']/g, function(m) { return map[m]; });
}



addForm.addEventListener('submit', addPassword);

generateBtn.addEventListener('click', generatePassword);

lengthInput.addEventListener('input', (e) => {
    lengthVal.textContent = e.target.value;
});

copyBtn.addEventListener('click', () => {
    if (generatedPasswordInput.value) {
        navigator.clipboard.writeText(generatedPasswordInput.value).then(() => {
            alert('Сгенерированный пароль скопирован!');
        });
    }
});

togglePasswordBtn.addEventListener('click', () => {
    const type = passwordInput.getAttribute('type') === 'password' ? 'text' : 'password';
    passwordInput.setAttribute('type', type);
    togglePasswordBtn.textContent = type === 'password' ? '👁️' : '🙈';
});


window.deletePassword = deletePassword;
window.copyPassword = copyPassword;

renderPasswords();
