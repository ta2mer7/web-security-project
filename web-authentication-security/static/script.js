// ==========================================
// 1. فحص قوة كلمة المرور (مُصحح ومنطقي)
// ==========================================
function checkPasswordStrength(password) {
    let strength = "Weak";
    let color = "red";

    // يجب أن تكون كلمة المرور أطول من 8 أحرف أولاً لتنتقل للمرحلة المتوسطة
    if (password.length >= 8) {
        strength = "Medium";
        color = "orange";

        // لا تصبح قوية جداً إلا إذا كانت طويلة + تحتوي على حرف كبير ورقم
        if (/[A-Z]/.test(password) && /[0-9]/.test(password)) {
            strength = "Strong";
            color = "lime";
        }
    }

    const el = document.getElementById("strength");
    if (el) {
        el.innerText = strength;
        el.style.color = color;
    }
}

// ==========================================
// 2. جلب البيانات من السيرفر (مُربوط بالأنيميشن)
// ==========================================
async function loadStats() {
    try {
        const response = await fetch("/api/stats");
        const data = await response.json();

        const attacksEl = document.getElementById("attacks");
        const usersEl = document.getElementById("usersLive");
        const threatsEl = document.getElementById("threats");

        // للحصول على مظهر احترافي، نقوم بتحريك الأرقام من 0 إلى القيمة الحقيقية القادمة من السيرفر
        if (attacksEl && attacksEl.innerText === "0") {
            animateValue("attacks", 0, data.failed, 2000);
        } else if (attacksEl) {
            attacksEl.innerText = data.failed; // تحديث مباشر بديل للأنيميشن في المرات القادمة
        }

        if (usersEl && usersEl.innerText === "0") {
            animateValue("usersLive", 0, data.users, 2000);
        } else if (usersEl) {
            usersEl.innerText = data.users;
        }

        if (threatsEl && threatsEl.innerText === "0") {
            animateValue("threats", 0, data.success, 2000);
        } else if (threatsEl) {
            threatsEl.innerText = data.success;
        }
    } catch (error) {
        console.log("Stats Fetch Error:", error);
    }
}

// تشغيل جلب البيانات فور تحميل الصفحة، وتحديثها تلقائياً كل 5 ثوانٍ
loadStats();
setInterval(loadStats, 5000);

// ==========================================
// 3. التنبيهات (Alerts)
// ==========================================
function showAlert(msg) {
    let box = document.getElementById("alertBox");
    if (!box) return;

    let alert = document.createElement("div");
    alert.className = "alert";
    alert.innerText = msg;

    box.appendChild(alert);

    setTimeout(() => {
        alert.remove();
    }, 3000);
}

// ==========================================
// 4. شاشة التحميل (Loader الموحد وبأنيميشن ناعم)
// ==========================================
window.addEventListener("load", () => {
    const loader = document.getElementById("loader");
    if (loader) {
        loader.style.transition = "opacity 0.5s ease";
        loader.style.opacity = "0";
        setTimeout(() => {
            loader.style.display = "none";
        }, 500);
    }
});

// ==========================================
// 5. أنيميشن شاشة الـ Terminal السيبرانية
// ==========================================
const terminal = document.getElementById("terminal");
if (terminal) {
    const lines = [
        "[OK] Firewall Enabled",
        "[OK] Database Connected",
        "[INFO] Monitoring Traffic...",
        "[OK] Secure Authentication Active",
        "[WARNING] Suspicious login blocked",
        "[INFO] Live Protection Enabled",
        "[OK] AI Threat Detection Running",
        "[OK] Encryption Active"
    ];

    let i = 0;
    function addLine() {
        if (i < lines.length) {
            let div = document.createElement("div");
            div.innerText = lines[i];
            terminal.appendChild(div);
            i++;
        } else {
            terminal.innerHTML = "";
            i = 0;
        }
    }
    setInterval(addLine, 1200);
}

// ==========================================
// 6. تأثير خلفية الماتريكس (Matrix Background)
// ==========================================
const canvas = document.getElementById("matrix");
if (canvas) {
    const ctx = canvas.getContext("2d");

    function resizeCanvas() {
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
    }
    resizeCanvas();
    window.addEventListener("resize", resizeCanvas);

    const letters = "01";
    const fontSize = 14;
    const columns = canvas.width / fontSize;
    const drops = [];

    for (let x = 0; x < columns; x++) {
        drops[x] = 1;
    }

    function drawMatrix() {
        ctx.fillStyle = "rgba(7, 17, 31, 0.08)"; // تم ربطه بلون خلفية موقعك الأصلي ليعطي عمقاً
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.fillStyle = "#00e5ff";
        ctx.font = fontSize + "px monospace";

        for (let i = 0; i < drops.length; i++) {
            const text = letters[Math.floor(Math.random() * letters.length)];
            ctx.fillText(text, i * fontSize, drops[i] * fontSize);

            if (drops[i] * fontSize > canvas.height && Math.random() > 0.975) {
                drops[i] = 0;
            }
            drops[i]++;
        }
    }
    setInterval(drawMatrix, 35);
}

// ==========================================
// 7. دالة تحريك الأرقام الاحترافية (Animate Value)
// ==========================================
function animateValue(id, start, end, duration) {
    let obj = document.getElementById(id);
    if (!obj || start === end) return;

    let range = end - start;
    let current = start;
    let increment = end > start ? 1 : -1;
    
    // حماية لتجنب القسمة على صفر إذا كان الرقم المستهدف صغيراً جداً
    let stepTime = Math.max(Math.abs(Math.floor(duration / range)), 10);

    let timer = setInterval(() => {
        current += increment;
        obj.innerText = current;

        if (current == end) {
            clearInterval(timer);
        }
    }, stepTime);
}

const password =
document.querySelector('input[name="password"]');

if(password){

password.addEventListener("input", () => {

const value = password.value;

const strength =
document.getElementById("strength");

if(value.length < 5){

strength.innerText = "Weak Password";

strength.style.color = "#ff4d4d";

}

else if(value.length < 8){

strength.innerText = "Medium Password";

strength.style.color = "#ffaa00";

}

else{

strength.innerText = "Strong Password";

strength.style.color = "#00ff95";

}

});

}