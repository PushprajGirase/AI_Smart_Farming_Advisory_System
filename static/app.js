/**
 * 🌾 Smart Farming Advisory System — Frontend JavaScript
 * Auth, Navigation, API calls, Reports, and UI interactions
 */

const API_BASE = window.location.origin;

// ===== GLOBAL STATE =====
let currentUser = null;
let lastCropResult = null; // store last crop result for report

// ===== NAVIGATION =====
function showSection(sectionId) {
    document.querySelectorAll('.section').forEach(s => s.classList.remove('active-section'));
    document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
    
    const section = document.getElementById(sectionId);
    if (section) {
        section.classList.add('active-section');
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
    
    const navLink = document.querySelector(`.nav-link[data-section="${sectionId}"]`);
    if (navLink) navLink.classList.add('active');

    if (sectionId === 'home') setTimeout(animateCounters, 300);
    if (sectionId === 'report') loadReport();
}

document.querySelectorAll('.nav-link').forEach(link => {
    link.addEventListener('click', (e) => {
        e.preventDefault();
        showSection(link.getAttribute('data-section'));
    });
});

// Navbar scroll effect
window.addEventListener('scroll', () => {
    const navbar = document.getElementById('navbar');
    navbar.classList.toggle('scrolled', window.scrollY > 50);
}, { passive: true });

// ===== AUTH: LOGIN & REGISTER =====
function openAuthModal() {
    document.getElementById('authModal').style.display = 'flex';
    showTab('login');
}

function closeAuthModal() {
    document.getElementById('authModal').style.display = 'none';
}

function showTab(tab) {
    document.querySelectorAll('.auth-tab').forEach(t => t.classList.remove('active-tab'));
    document.getElementById(tab + 'Tab').classList.add('active-tab');
}

async function handleLogin(e) {
    e.preventDefault();
    const phone = document.getElementById('loginPhone').value.trim();
    const password = document.getElementById('loginPassword').value;
    
    if (!phone || !password) return showToast('फोन और पासवर्ड भरें', 'warning');
    
    try {
        const res = await fetch(`${API_BASE}/api/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ phone, password })
        });
        const data = await res.json();
        
        if (data.status === 'success') {
            currentUser = data.user;
            updateUserUI();
            closeAuthModal();
            showToast('लॉगिन सफल! स्वागत है ' + data.user.name, 'success');
        } else {
            showToast(data.error || 'लॉगिन विफल', 'error');
        }
    } catch (err) {
        showToast('सर्वर से कनेक्ट नहीं हो पा रहा', 'error');
    }
    return false;
}

async function handleRegister(e) {
    e.preventDefault();
    const name = document.getElementById('regName').value.trim();
    const phone = document.getElementById('regPhone').value.trim();
    const email = document.getElementById('regEmail').value.trim();
    const location = document.getElementById('regLocation').value.trim();
    const state = document.getElementById('regState').value;
    const password = document.getElementById('regPassword').value;
    
    if (!name || !phone || !password) return showToast('नाम, फोन और पासवर्ड भरें', 'warning');
    if (phone.length < 10) return showToast('सही फोन नंबर भरें', 'warning');
    if (password.length < 4) return showToast('पासवर्ड कम से कम 4 अक्षर का हो', 'warning');
    
    try {
        const res = await fetch(`${API_BASE}/api/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, phone, email, location, state, password })
        });
        const data = await res.json();
        
        if (data.status === 'success') {
            currentUser = data.user;
            updateUserUI();
            closeAuthModal();
            showToast('खाता बनाया गया! स्वागत है ' + data.user.name, 'success');
        } else {
            showToast(data.error || 'रजिस्ट्रेशन विफल', 'error');
        }
    } catch (err) {
        showToast('सर्वर से कनेक्ट नहीं हो पा रहा', 'error');
    }
    return false;
}

async function handleLogout() {
    try { await fetch(`${API_BASE}/api/auth/logout`, { method: 'POST' }); } catch {}
    currentUser = null;
    updateUserUI();
    showToast('लॉगआउट हो गया', 'info');
    if (document.querySelector('.section.active-section')?.id === 'report') {
        showSection('home');
    }
}

function updateUserUI() {
    const authBtn = document.getElementById('authBtn');
    const userMenu = document.getElementById('userMenu');
    const reportPrompt = document.getElementById('reportLoginPrompt');
    const reportContent = document.getElementById('reportContent');
    
    if (currentUser) {
        authBtn.style.display = 'none';
        userMenu.style.display = 'flex';
        document.getElementById('userName').textContent = currentUser.name;
        if (reportPrompt) reportPrompt.style.display = 'none';
        if (reportContent) reportContent.style.display = 'block';
    } else {
        authBtn.style.display = 'block';
        userMenu.style.display = 'none';
        if (reportPrompt) reportPrompt.style.display = 'block';
        if (reportContent) reportContent.style.display = 'none';
    }
}

// Check login status on load
async function checkAuth() {
    try {
        const res = await fetch(`${API_BASE}/api/auth/me`);
        const data = await res.json();
        if (data.status === 'success') {
            currentUser = data.user;
            updateUserUI();
        }
    } catch {}
}

// ===== COUNTER ANIMATION =====
let countersAnimated = false;
function animateCounters() {
    if (countersAnimated) return;
    countersAnimated = true;
    document.querySelectorAll('[data-counter]').forEach(el => {
        const target = parseInt(el.getAttribute('data-counter'));
        const suffix = el.textContent.includes('%') ? '%' : '+';
        let current = 0;
        const increment = Math.ceil(target / 40);
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) { current = target; clearInterval(timer); }
            el.textContent = current + suffix;
        }, 30);
    });
}

// ===== SLIDER VALUES =====
function updateSliderValue(id) {
    const slider = document.getElementById(id);
    const display = document.getElementById(`${id}-val`);
    if (!slider || !display) return;
    let val = slider.value;
    if (id === 'temperature') val += '°C';
    else if (id === 'humidity') val += '%';
    else if (id === 'rainfall') val += ' mm';
    display.textContent = val;
    const pct = ((slider.value - slider.min) / (slider.max - slider.min)) * 100;
    slider.style.background = `linear-gradient(to right, #22c55e ${pct}%, #111c30 ${pct}%)`;
}

function initSliders() {
    ['nitrogen', 'phosphorus', 'potassium', 'temperature', 'humidity', 'ph', 'rainfall'].forEach(id => {
        const s = document.getElementById(id);
        if (s) {
            const pct = ((s.value - s.min) / (s.max - s.min)) * 100;
            s.style.background = `linear-gradient(to right, #22c55e ${pct}%, #111c30 ${pct}%)`;
        }
    });
}

// ===== CROP RECOMMENDATION =====
async function predictCrop(event) {
    event.preventDefault();
    const btn = document.getElementById('cropBtn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');
    btnText.style.display = 'none'; btnLoader.style.display = 'inline'; btn.disabled = true;
    
    const soilData = {
        N: parseFloat(document.getElementById('nitrogen').value),
        P: parseFloat(document.getElementById('phosphorus').value),
        K: parseFloat(document.getElementById('potassium').value),
        temperature: parseFloat(document.getElementById('temperature').value),
        humidity: parseFloat(document.getElementById('humidity').value),
        ph: parseFloat(document.getElementById('ph').value),
        rainfall: parseFloat(document.getElementById('rainfall').value),
        language: document.getElementById('languageSelect').value
    };
    
    try {
        const response = await fetch(`${API_BASE}/api/crop/recommend`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(soilData)
        });
        const result = await response.json();
        
        if (result.status === 'success' && result.recommendations) {
            lastCropResult = { soil: soilData, recommendations: result.recommendations, time: new Date().toISOString() };
            displayCropResults(result.recommendations);
            
            // Auto-save if logged in
            if (currentUser) {
                try {
                    await fetch(`${API_BASE}/api/auth/save-crop`, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({ soil_data: soilData, recommendations: result.recommendations })
                    });
                } catch {}
            }
        } else {
            showToast(result.error || 'कुछ गलत हो गया', 'error');
        }
    } catch (error) {
        showToast('सर्वर से कनेक्ट नहीं हो पा रहा: ' + error.message, 'error');
    } finally {
        btnText.style.display = 'inline'; btnLoader.style.display = 'none'; btn.disabled = false;
    }
    return false;
}

function displayCropResults(recommendations) {
    const container = document.getElementById('cropCards');
    const resultDiv = document.getElementById('cropResult');
    container.innerHTML = recommendations.map((crop, idx) => `
        <div class="crop-result-card" style="animation: fadeSlideIn 0.6s ease ${idx * 0.15}s both">
            <span class="crop-emoji">${crop.emoji || '🌱'}</span>
            <div class="crop-name">${crop.crop_local || crop.crop}</div>
            <div class="crop-name-en">${crop.crop}</div>
            <div class="crop-confidence">${crop.confidence}%</div>
            <div class="crop-meta">
                <span>📅 ${crop.season || '-'}</span>
                <span>💧 पानी: ${crop.water_need || '-'}</span>
            </div>
        </div>
    `).join('');
    resultDiv.style.display = 'block';
    resultDiv.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// ===== PEST DETECTION =====
let selectedFile = null;

function handleImageUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    selectedFile = file;
    const reader = new FileReader();
    reader.onload = (e) => {
        document.getElementById('previewImg').src = e.target.result;
        document.getElementById('imagePreview').style.display = 'block';
        document.getElementById('dropZone').style.display = 'none';
        document.getElementById('pestBtn').style.display = 'block';
        document.getElementById('pestResult').style.display = 'none';
    };
    reader.readAsDataURL(file);
}

function clearImage() {
    selectedFile = null;
    document.getElementById('pestImage').value = '';
    document.getElementById('imagePreview').style.display = 'none';
    document.getElementById('dropZone').style.display = 'block';
    document.getElementById('pestBtn').style.display = 'none';
    document.getElementById('pestResult').style.display = 'none';
}

async function detectPest() {
    if (!selectedFile) return showToast('कृपया पहले एक फोटो चुनें', 'warning');
    const btn = document.getElementById('pestBtn');
    const btnText = btn.querySelector('.btn-text');
    const btnLoader = btn.querySelector('.btn-loader');
    btnText.style.display = 'none'; btnLoader.style.display = 'inline'; btn.disabled = true;
    
    const formData = new FormData();
    formData.append('image', selectedFile);
    formData.append('language', document.getElementById('languageSelect').value);
    
    try {
        const response = await fetch(`${API_BASE}/api/pest/detect`, { method: 'POST', body: formData });
        const result = await response.json();
        if (result.status === 'success') {
            displayPestResult(result);
        } else {
            showToast(result.error || 'विश्लेषण विफल', 'error');
        }
    } catch (error) {
        showToast('सर्वर से कनेक्ट नहीं हो पा रहा: ' + error.message, 'error');
    } finally {
        btnText.style.display = 'inline'; btnLoader.style.display = 'none'; btn.disabled = false;
    }
}

function displayPestResult(result) {
    document.getElementById('pestIcon').textContent = result.is_healthy ? '✅' : '🦠';
    document.getElementById('pestDisease').textContent = result.disease;
    const confBar = document.getElementById('pestConfidence');
    confBar.style.width = '0%';
    setTimeout(() => { confBar.style.width = result.confidence + '%'; }, 100);
    document.getElementById('pestConfText').textContent = result.confidence + '%';
    document.getElementById('pestTreatment').textContent = result.treatment;
    document.getElementById('pestResult').style.display = 'block';
    document.getElementById('pestResult').scrollIntoView({ behavior: 'smooth', block: 'center' });
}

// Drag and drop
const dropZone = document.getElementById('dropZone');
if (dropZone) {
    ['dragenter', 'dragover'].forEach(evt => {
        dropZone.addEventListener(evt, (e) => { e.preventDefault(); dropZone.classList.add('drag-over'); });
    });
    ['dragleave', 'drop'].forEach(evt => {
        dropZone.addEventListener(evt, (e) => { e.preventDefault(); dropZone.classList.remove('drag-over'); });
    });
    dropZone.addEventListener('drop', (e) => {
        const file = e.dataTransfer.files[0];
        if (file && file.type.startsWith('image/')) {
            const input = document.getElementById('pestImage');
            const dt = new DataTransfer(); dt.items.add(file); input.files = dt.files;
            handleImageUpload({ target: { files: [file] } });
        }
    });
}

// ===== WEATHER (with quick city select) =====
function selectCity(city) {
    document.getElementById('cityInput').value = city;
    document.querySelectorAll('.city-chip').forEach(c => c.classList.remove('active-city'));
    event.target.classList.add('active-city');
    getWeather();
}

async function getWeather() {
    const city = document.getElementById('cityInput').value.trim();
    if (!city) return showToast('कृपया शहर का नाम लिखें', 'warning');
    const lang = document.getElementById('languageSelect').value;
    
    try {
        const res = await fetch(`${API_BASE}/api/weather/${city}?language=${lang}`);
        const data = await res.json();
        if (data.status === 'success') { displayWeather(data); } else { showToast(data.error || 'मौसम जानकारी नहीं मिली', 'error'); return; }
        
        const fRes = await fetch(`${API_BASE}/api/weather/${city}/forecast?language=${lang}`);
        const fData = await fRes.json();
        if (fData.status === 'success') { displayForecast(fData.forecast); }
    } catch (error) {
        showToast('सर्वर से कनेक्ट नहीं हो पा रहा: ' + error.message, 'error');
    }
}

function displayWeather(data) {
    const icons = { '01d':'☀️','01n':'🌙','02d':'⛅','02n':'☁️','03d':'☁️','03n':'☁️','04d':'☁️','04n':'☁️','09d':'🌧️','09n':'🌧️','10d':'🌦️','10n':'🌧️','11d':'⛈️','11n':'⛈️','13d':'❄️','13n':'❄️','50d':'🌫️','50n':'🌫️' };
    document.getElementById('weatherIcon').textContent = icons[data.icon] || '🌤️';
    document.getElementById('weatherTemp').textContent = data.temperature + '°C';
    document.getElementById('weatherCity').textContent = data.city;
    document.getElementById('weatherDesc').textContent = data.description;
    document.getElementById('weatherHumidity').textContent = data.humidity + '%';
    document.getElementById('weatherWind').textContent = data.wind_speed + ' km/h';
    document.getElementById('weatherFeels').textContent = Math.round(data.feels_like) + '°C';
    
    const tipsDiv = document.getElementById('farmingTips');
    const lang = document.getElementById('languageSelect').value;
    const label = lang === 'en' ? '🌾 Farming Suggestions' : '🌾 खेती सुझाव';
    if (data.farming_tips && data.farming_tips.length > 0) {
        tipsDiv.innerHTML = `<h3 style="font-family:var(--font-hindi);margin-bottom:14px;font-size:1.1rem">${label}</h3>` + 
            data.farming_tips.map((tip, i) => `<div class="tip-card" style="animation:fadeSlideIn 0.5s ease ${i*0.1}s both">${tip}</div>`).join('');
    } else { tipsDiv.innerHTML = ''; }
    document.getElementById('weatherResult').style.display = 'block';
}

function displayForecast(forecast) {
    const icons = { 'Clear':'☀️','Clouds':'☁️','Rain':'🌧️','Drizzle':'🌦️','Thunderstorm':'⛈️','Snow':'❄️','Mist':'🌫️','Haze':'🌫️','Partly cloudy':'⛅','Light rain':'🌦️','Cloudy':'☁️' };
    const dayNames = { hi:['रवि','सोम','मंगल','बुध','गुरु','शुक्र','शनि'], en:['Sun','Mon','Tue','Wed','Thu','Fri','Sat'], mr:['रवि','सोम','मंगळ','बुध','गुरु','शुक्र','शनि'] };
    const lang = document.getElementById('languageSelect').value;
    const days = dayNames[lang] || dayNames.hi;
    const container = document.getElementById('forecastCards');
    container.innerHTML = forecast.map((day, i) => {
        const d = new Date(day.date);
        return `<div class="forecast-card" style="animation:fadeSlideIn 0.5s ease ${i*0.1}s both">
            <div class="forecast-date">${days[d.getDay()]}<br>${d.getDate()}/${d.getMonth()+1}</div>
            <div class="forecast-icon">${icons[day.description]||'🌤️'}</div>
            <div class="forecast-temp"><strong>${Math.round(day.temp_max)}°</strong> / ${Math.round(day.temp_min)}°</div>
        </div>`;
    }).join('');
    document.getElementById('forecastResult').style.display = 'block';
}

// ===== MARKET PRICES =====
async function getMarketPrices() {
    const crop = document.getElementById('cropSelect').value;
    const lang = document.getElementById('languageSelect').value;
    try {
        const res = await fetch(`${API_BASE}/api/market/${crop}?language=${lang}`);
        const data = await res.json();
        if (data.status === 'success') { displayMarketPrices(data); } else { showToast(data.error || 'भाव नहीं मिले', 'error'); }
    } catch (error) {
        showToast('सर्वर से कनेक्ट नहीं हो पा रहा: ' + error.message, 'error');
    }
}

function displayMarketPrices(data) {
    if (data.best_market) {
        document.getElementById('bestMarket').textContent = data.best_market.market;
        animatePrice(document.getElementById('bestPrice'), data.best_market.modal_price);
    }
    const tbody = document.getElementById('priceTableBody');
    tbody.innerHTML = data.prices.map((p, i) => `
        <tr style="animation:fadeSlideIn 0.4s ease ${i*0.08}s both">
            <td>${p.market}</td>
            <td>₹${p.min_price.toLocaleString()}</td>
            <td>₹${p.max_price.toLocaleString()}</td>
            <td class="${i===0?'price-highlight':''}">₹${p.modal_price.toLocaleString()}</td>
        </tr>
    `).join('');
    document.getElementById('marketResult').style.display = 'block';
    document.getElementById('marketResult').scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function animatePrice(el, target) {
    let cur = 0; const inc = Math.ceil(target / 30);
    const t = setInterval(() => { cur += inc; if (cur >= target) { cur = target; clearInterval(t); } el.textContent = '₹' + cur.toLocaleString(); }, 30);
}

// ===== REPORT SYSTEM =====
async function loadReport() {
    if (!currentUser) return;
    
    document.getElementById('reportUserName').textContent = currentUser.name;
    document.getElementById('reportUserDetails').textContent = 
        `📱 ${currentUser.phone} | 📍 ${currentUser.location || '-'}, ${currentUser.state || '-'}`;
    
    try {
        const res = await fetch(`${API_BASE}/api/auth/report`);
        const data = await res.json();
        
        if (data.status === 'success') {
            renderReportHistory(data.history);
        }
    } catch (err) {
        showToast('रिपोर्ट लोड नहीं हो पाई', 'error');
    }
}

function renderReportHistory(history) {
    const container = document.getElementById('reportHistory');
    const emptyDiv = document.getElementById('reportEmpty');
    
    if (!history || history.length === 0) {
        emptyDiv.style.display = 'block';
        container.innerHTML = '';
        return;
    }
    
    emptyDiv.style.display = 'none';
    container.innerHTML = history.map((item, idx) => {
        const date = new Date(item.created_at);
        const dateStr = date.toLocaleDateString('hi-IN', { day: 'numeric', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit' });
        const recs = item.all_recommendations || [];
        const topCrop = recs[0] || {};
        
        return `
        <div class="report-card" style="animation:fadeSlideIn 0.5s ease ${idx*0.08}s both">
            <div class="report-card-header">
                <div class="report-top-crop">
                    <span class="crop-emoji">${topCrop.emoji || '🌱'}</span>
                    <strong>${topCrop.crop_local || topCrop.crop || item.recommended_crop || '-'}</strong>
                    <span style="color:var(--dark-muted);font-size:0.85rem">(${item.confidence || 0}%)</span>
                </div>
                <span class="report-date">📅 ${dateStr}</span>
            </div>
            <div class="report-soil-grid">
                <div class="report-soil-item"><span class="label">N</span><span class="value">${item.nitrogen}</span></div>
                <div class="report-soil-item"><span class="label">P</span><span class="value">${item.phosphorus}</span></div>
                <div class="report-soil-item"><span class="label">K</span><span class="value">${item.potassium}</span></div>
                <div class="report-soil-item"><span class="label">Temp</span><span class="value">${item.temperature}°C</span></div>
                <div class="report-soil-item"><span class="label">Humidity</span><span class="value">${item.humidity}%</span></div>
                <div class="report-soil-item"><span class="label">pH</span><span class="value">${item.ph}</span></div>
                <div class="report-soil-item"><span class="label">Rain</span><span class="value">${item.rainfall}mm</span></div>
                <div class="report-soil-item"><span class="label">Top</span><span class="value">#${idx+1}</span></div>
            </div>
            <div class="report-crops-row">
                ${recs.map((r, i) => `
                    <span class="report-crop-chip ${i===0?'top-pick':''}">
                        ${r.emoji||'🌱'} ${r.crop_local||r.crop} — ${r.confidence}%
                    </span>
                `).join('')}
            </div>
        </div>`;
    }).join('');
}

// Download last crop result as report
function downloadCropReport() {
    if (!lastCropResult) return showToast('पहले फसल सलाह लें', 'warning');
    generateAndDownloadReport([{
        soil: lastCropResult.soil,
        recommendations: lastCropResult.recommendations,
        time: lastCropResult.time
    }], 'crop_report');
}

// Download full report history
async function downloadFullReport() {
    if (!currentUser) return showToast('लॉगिन करें', 'warning');
    try {
        const res = await fetch(`${API_BASE}/api/auth/report`);
        const data = await res.json();
        if (data.status === 'success' && data.history.length > 0) {
            const items = data.history.map(h => ({
                soil: { N: h.nitrogen, P: h.phosphorus, K: h.potassium, temperature: h.temperature, humidity: h.humidity, ph: h.ph, rainfall: h.rainfall },
                recommendations: h.all_recommendations || [],
                time: h.created_at
            }));
            generateAndDownloadReport(items, 'full_farming_report');
        } else {
            showToast('कोई रिपोर्ट डेटा नहीं मिला', 'warning');
        }
    } catch { showToast('रिपोर्ट लोड नहीं हो पाई', 'error'); }
}

function generateAndDownloadReport(items, filename) {
    const lang = document.getElementById('languageSelect').value;
    const isEn = lang === 'en';
    const userName = currentUser ? currentUser.name : (isEn ? 'Farmer' : 'किसान');
    const now = new Date().toLocaleDateString('hi-IN', { day:'numeric', month:'long', year:'numeric' });
    
    let html = `<!DOCTYPE html><html><head><meta charset="UTF-8">
    <title>${isEn ? 'Smart Farming Report' : 'स्मार्ट खेती रिपोर्ट'}</title>
    <style>
        body{font-family:'Segoe UI','Noto Sans Devanagari',sans-serif;margin:0;padding:20px;background:#fff;color:#1a1a2e;font-size:14px}
        .header{text-align:center;border-bottom:3px solid #16a34a;padding-bottom:16px;margin-bottom:24px}
        .header h1{color:#16a34a;font-size:22px;margin:0 0 4px}
        .header p{color:#666;font-size:13px;margin:0}
        .user-info{background:#f0fdf4;border:1px solid #bbf7d0;border-radius:8px;padding:12px 16px;margin-bottom:20px;display:flex;justify-content:space-between}
        .report-item{border:1px solid #e2e8f0;border-radius:10px;padding:16px;margin-bottom:16px;page-break-inside:avoid}
        .report-item h3{color:#16a34a;margin:0 0 10px;font-size:15px}
        .soil-grid{display:grid;grid-template-columns:repeat(7,1fr);gap:6px;margin-bottom:12px}
        .soil-box{text-align:center;background:#f8fafc;border:1px solid #e2e8f0;border-radius:6px;padding:6px 2px}
        .soil-box .label{font-size:10px;color:#64748b;display:block}
        .soil-box .val{font-size:14px;font-weight:700;color:#16a34a}
        .crops{display:flex;gap:8px;flex-wrap:wrap}
        .crop-tag{padding:4px 12px;border-radius:50px;font-size:12px;border:1px solid #bbf7d0;background:#f0fdf4}
        .crop-tag.top{background:#16a34a;color:#fff;border-color:#16a34a;font-weight:700}
        .footer{text-align:center;margin-top:30px;padding-top:12px;border-top:1px solid #e2e8f0;color:#94a3b8;font-size:11px}
        @media print{body{padding:10px}.report-item{break-inside:avoid}}
    </style></head><body>
    <div class="header">
        <h1>🌾 ${isEn ? 'Smart Farming Advisory Report' : 'स्मार्ट खेती सलाह रिपोर्ट'}</h1>
        <p>${isEn ? 'AI-Powered Crop Recommendation Analysis' : 'AI-संचालित फसल सिफारिश विश्लेषण'}</p>
    </div>
    <div class="user-info">
        <span>👨‍🌾 <strong>${userName}</strong></span>
        <span>📅 ${now}</span>
        <span>${isEn ? 'Total Queries' : 'कुल सलाह'}: <strong>${items.length}</strong></span>
    </div>`;
    
    items.forEach((item, idx) => {
        const s = item.soil || {};
        const recs = item.recommendations || [];
        const top = recs[0] || {};
        const d = item.time ? new Date(item.time).toLocaleString('hi-IN') : '-';
        
        html += `<div class="report-item">
            <h3>${top.emoji||'🌱'} ${isEn?'Query':'सलाह'} #${idx+1} — ${top.crop_local||top.crop||'-'} (${top.confidence||0}%)</h3>
            <p style="font-size:11px;color:#94a3b8;margin:0 0 8px">📅 ${d}</p>
            <div class="soil-grid">
                <div class="soil-box"><span class="label">N</span><span class="val">${s.N||0}</span></div>
                <div class="soil-box"><span class="label">P</span><span class="val">${s.P||0}</span></div>
                <div class="soil-box"><span class="label">K</span><span class="val">${s.K||0}</span></div>
                <div class="soil-box"><span class="label">Temp</span><span class="val">${s.temperature||0}°</span></div>
                <div class="soil-box"><span class="label">${isEn?'Humidity':'नमी'}</span><span class="val">${s.humidity||0}%</span></div>
                <div class="soil-box"><span class="label">pH</span><span class="val">${s.ph||0}</span></div>
                <div class="soil-box"><span class="label">${isEn?'Rain':'वर्षा'}</span><span class="val">${s.rainfall||0}mm</span></div>
            </div>
            <div class="crops">
                ${recs.map((r, i) => `<span class="crop-tag ${i===0?'top':''}">${r.emoji||'🌱'} ${r.crop_local||r.crop} ${r.confidence}% | ${r.season||'-'} | 💧${r.water_need||'-'}</span>`).join('')}
            </div>
        </div>`;
    });
    
    html += `<div class="footer">
        <p>🌾 ${isEn ? 'Smart Farming Advisory System — AI-Powered Report' : 'स्मार्ट खेती सलाहकार — AI रिपोर्ट'}</p>
        <p>${isEn ? 'This report helps plan your next farming season based on AI analysis.' : 'यह रिपोर्ट AI विश्लेषण के आधार पर आपके अगले खेती सीजन की योजना बनाने में मदद करती है।'}</p>
    </div></body></html>`;
    
    const blob = new Blob([html], { type: 'text/html' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `${filename}_${new Date().toISOString().slice(0,10)}.html`;
    a.click();
    URL.revokeObjectURL(url);
    showToast(lang === 'en' ? 'Report downloaded!' : 'रिपोर्ट डाउनलोड हो गई!', 'success');
}

// ===== TOAST =====
function showToast(message, type = 'info') {
    const existing = document.querySelector('.toast-notification');
    if (existing) existing.remove();
    const toast = document.createElement('div');
    toast.className = `toast-notification toast-${type}`;
    const icons = { info:'ℹ️', error:'❌', warning:'⚠️', success:'✅' };
    toast.innerHTML = `<span>${icons[type]||'ℹ️'}</span> <span>${message}</span>`;
    toast.style.cssText = `position:fixed;bottom:24px;right:24px;z-index:9999;display:flex;align-items:center;gap:10px;padding:14px 24px;border-radius:14px;background:rgba(13,20,38,0.92);backdrop-filter:blur(20px);border:1px solid ${type==='error'?'rgba(239,68,68,0.3)':type==='warning'?'rgba(251,191,36,0.3)':'rgba(34,197,94,0.3)'};color:#e2e8f0;font-size:0.9rem;font-family:var(--font-hindi);box-shadow:0 8px 30px rgba(0,0,0,0.3);animation:toastIn 0.4s cubic-bezier(0.22,1,0.36,1);max-width:400px;`;
    document.body.appendChild(toast);
    setTimeout(() => { toast.style.animation = 'toastOut 0.3s ease forwards'; setTimeout(() => toast.remove(), 300); }, 4000);
}
const toastStyles = document.createElement('style');
toastStyles.textContent = `@keyframes toastIn{from{transform:translateX(100px);opacity:0}to{transform:translateX(0);opacity:1}}@keyframes toastOut{from{transform:translateX(0);opacity:1}to{transform:translateX(100px);opacity:0}}`;
document.head.appendChild(toastStyles);

// ===== TRANSLATIONS =====
const translations = {
    hi: {
        nav_brand:"स्मार्ट खेती सलाहकार", nav_home:"🏠 होम", nav_crop:"🌱 फसल", nav_pest:"🐛 कीट", nav_weather:"🌤️ मौसम", nav_market:"💰 बाज़ार", nav_report:"📊 रिपोर्ट",
        hero_title:'<span class="gradient-text">स्मार्ट खेती</span><br>सलाहकार प्रणाली',
        hero_subtitle:"AI की शक्ति से अपनी खेती को बेहतर बनाएं। फसल सलाह, कीट पहचान, मौसम अलर्ट और बाज़ार भाव — सब एक जगह।",
        stat_crops:"फसलें", stat_pests:"रोग पहचान", stat_accuracy:"सटीकता",
        card_crop_title:"फसल सलाह", card_crop_desc:"मिट्टी और मौसम के अनुसार सर्वोत्तम फसल चुनें",
        card_pest_title:"कीट पहचान", card_pest_desc:"पत्ती की फोटो से रोग पहचानें और उपचार पाएं",
        card_weather_title:"मौसम अलर्ट", card_weather_desc:"5 दिन का पूर्वानुमान और खेती सुझाव",
        card_market_title:"बाज़ार भाव", card_market_desc:"मंडी के ताज़ा भाव जानें",
        section_crop_title:'🌾 <span class="gradient-text">फसल सलाह</span> — Crop Recommendation',
        section_crop_desc:"अपनी मिट्टी और मौसम की जानकारी दें, AI सबसे अच्छी फसल बताएगा",
        section_pest_title:'🐛 <span class="gradient-text">कीट पहचान</span> — Pest Detection',
        section_pest_desc:"पत्ती की फोटो अपलोड करें, AI रोग और उपचार बताएगा",
        section_weather_title:'🌤️ <span class="gradient-text">मौसम अलर्ट</span> — Weather Alerts',
        section_weather_desc:"अपने शहर का मौसम और खेती सुझाव पाएं",
        section_market_title:'💰 <span class="gradient-text">बाज़ार भाव</span> — Market Prices',
        section_market_desc:"मंडी के ताज़ा भाव जानें और सबसे अच्छा दाम पाएं",
        section_report_title:'📊 <span class="gradient-text">मेरी रिपोर्ट</span> — My Report',
        section_report_desc:"अपनी सभी फसल सलाह की रिपोर्ट देखें और डाउनलोड करें",
        label_n:"🧪 नाइट्रोजन (N)", label_p:"🧪 फॉस्फोरस (P)", label_k:"🧪 पोटैशियम (K)",
        label_temp:"🌡️ तापमान (°C)", label_humidity:"💧 नमी (%)", label_ph:"⚗️ pH मान", label_rainfall:"🌧️ वर्षा (mm)",
        btn_crop:"🌾 फसल सलाह लें", label_recommended:"✅ अनुशंसित फसलें",
        upload_text:"फोटो यहां खींचें या क्लिक करें", btn_detect:"🔍 रोग पहचानें", btn_clear_image:"🗑️ दूसरी फोटो लें",
        treatment_label:"💊 उपचार:", quick_cities:"⚡ जल्दी चुनें:",
        search_city:"शहर का नाम लिखें (जैसे Nashik, Pune)", btn_weather:"🔍 मौसम देखें",
        label_humidity_short:"नमी", label_wind:"हवा", label_feels:"अनुभव",
        label_forecast:"📅 5-दिन का पूर्वानुमान", btn_market:"💰 भाव देखें",
        best_price_badge:"🏆 सबसे अच्छा भाव", table_mandi:"मंडी", table_min:"न्यूनतम ₹", table_max:"अधिकतम ₹", table_model:"मॉडल ₹",
        crop_onion:"🧅 प्याज", crop_tomato:"🍅 टमाटर", crop_potato:"🥔 आलू", crop_wheat:"🌾 गेहूं", crop_rice:"🍚 चावल",
        crop_soyabean:"🫘 सोयाबीन", crop_cotton:"🌿 कपास", crop_maize:"🌽 मक्का", crop_gram:"🫘 चना",
        crop_sugarcane:"🎋 गन्ना", crop_groundnut:"🥜 मूंगफली", crop_banana:"🍌 केला",
        per_quintal:"प्रति क्विंटल",
        btn_login:"🔑 लॉगिन", btn_download_report:"📥 रिपोर्ट डाउनलोड करें",
        btn_refresh_report:"🔄 रिपोर्ट अपडेट करें", btn_download_full_report:"📥 पूरी रिपोर्ट डाउनलोड करें",
        btn_go_crop:"🌾 फसल सलाह लें",
        report_login_needed:"रिपोर्ट देखने के लिए लॉगिन करें",
        report_login_msg:"लॉगिन करने के बाद आपकी सभी फसल सलाह की रिपोर्ट यहाँ दिखेगी",
        report_empty:"अभी तक कोई फसल सलाह नहीं ली। फसल सेक्शन में जाकर सलाह लें!",
        auth_login_title:"लॉगिन करें", auth_login_desc:"अपना खाता एक्सेस करें",
        auth_register_title:"नया खाता", auth_register_desc:"मुफ्त खाता बनाएं",
        auth_phone:"📱 फोन नंबर", auth_password:"🔒 पासवर्ड", auth_name:"👤 पूरा नाम",
        auth_email:"📧 ईमेल (वैकल्पिक)", auth_location:"📍 शहर", auth_state:"🏛️ राज्य",
        auth_login_btn:"🔑 लॉगिन करें", auth_register_btn:"✅ खाता बनाएं",
        auth_no_account:'खाता नहीं है? <a href="#" onclick="showTab(\'register\')">नया खाता बनाएं</a>',
        auth_has_account:'पहले से खाता है? <a href="#" onclick="showTab(\'login\')">लॉगिन करें</a>',
        footer_title:"🌾 स्मार्ट खेती सलाहकार — AI-Powered Smart Farming Advisory System"
    },
    en: {
        nav_brand:"Smart Farming Advisor", nav_home:"🏠 Home", nav_crop:"🌱 Crop", nav_pest:"🐛 Pest", nav_weather:"🌤️ Weather", nav_market:"💰 Market", nav_report:"📊 Report",
        hero_title:'<span class="gradient-text">Smart Farming</span><br>Advisory System',
        hero_subtitle:"Empower your farming with AI. Crop advice, pest detection, weather alerts, and market prices — all in one place.",
        stat_crops:"Crops", stat_pests:"Diseases", stat_accuracy:"Accuracy",
        card_crop_title:"Crop Advice", card_crop_desc:"Choose best crops based on soil and weather",
        card_pest_title:"Pest Detection", card_pest_desc:"Identify diseases from leaf photos and get cures",
        card_weather_title:"Weather Alerts", card_weather_desc:"5-day forecast and farming suggestions",
        card_market_title:"Market Prices", card_market_desc:"Know latest prices in your local mandi",
        section_crop_title:'🌾 <span class="gradient-text">Crop Advice</span> — AI Recommendation',
        section_crop_desc:"Enter soil and weather details for AI recommendation",
        section_pest_title:'🐛 <span class="gradient-text">Pest Detection</span> — AI Analysis',
        section_pest_desc:"Upload a leaf photo and AI will identify the disease and suggest treatment",
        section_weather_title:'🌤️ <span class="gradient-text">Weather Alerts</span> — Farming Intelligence',
        section_weather_desc:"Get weather data and farming suggestions for your city",
        section_market_title:'💰 <span class="gradient-text">Market Prices</span> — Mandi Intelligence',
        section_market_desc:"Know latest mandi prices and get the best deal",
        section_report_title:'📊 <span class="gradient-text">My Report</span> — Farming Analytics',
        section_report_desc:"View and download all your crop advisories to plan your next season",
        label_n:"🧪 Nitrogen (N)", label_p:"🧪 Phosphorus (P)", label_k:"🧪 Potassium (K)",
        label_temp:"🌡️ Temp (°C)", label_humidity:"💧 Humidity (%)", label_ph:"⚗️ pH Value", label_rainfall:"🌧️ Rainfall (mm)",
        btn_crop:"🌾 Get Crop Advice", label_recommended:"✅ Recommended Crops",
        upload_text:"Drag photo here or click to upload", btn_detect:"🔍 Detect Disease", btn_clear_image:"🗑️ Choose Another",
        treatment_label:"💊 Treatment:", quick_cities:"⚡ Quick Pick:",
        search_city:"Enter city name (e.g. Nashik, Pune)", btn_weather:"🔍 View Weather",
        label_humidity_short:"Humidity", label_wind:"Wind", label_feels:"Feels like",
        label_forecast:"📅 5-Day Forecast", btn_market:"💰 View Prices",
        best_price_badge:"🏆 Best Price", table_mandi:"Mandi", table_min:"Min ₹", table_max:"Max ₹", table_model:"Model ₹",
        crop_onion:"🧅 Onion", crop_tomato:"🍅 Tomato", crop_potato:"🥔 Potato", crop_wheat:"🌾 Wheat", crop_rice:"🍚 Rice",
        crop_soyabean:"🫘 Soyabean", crop_cotton:"🌿 Cotton", crop_maize:"🌽 Maize", crop_gram:"🫘 Gram",
        crop_sugarcane:"🎋 Sugarcane", crop_groundnut:"🥜 Groundnut", crop_banana:"🍌 Banana",
        per_quintal:"per Quintal",
        btn_login:"🔑 Login", btn_download_report:"📥 Download Report",
        btn_refresh_report:"🔄 Refresh Report", btn_download_full_report:"📥 Download Full Report",
        btn_go_crop:"🌾 Get Crop Advice",
        report_login_needed:"Login to view reports",
        report_login_msg:"After login, all your crop advisory reports will appear here",
        report_empty:"No crop advisories yet. Go to the Crop section to get started!",
        auth_login_title:"Login", auth_login_desc:"Access your account",
        auth_register_title:"Create Account", auth_register_desc:"Sign up for free",
        auth_phone:"📱 Phone Number", auth_password:"🔒 Password", auth_name:"👤 Full Name",
        auth_email:"📧 Email (Optional)", auth_location:"📍 City", auth_state:"🏛️ State",
        auth_login_btn:"🔑 Login", auth_register_btn:"✅ Create Account",
        auth_no_account:'No account? <a href="#" onclick="showTab(\'register\')">Create one</a>',
        auth_has_account:'Already have an account? <a href="#" onclick="showTab(\'login\')">Login</a>',
        footer_title:"🌾 Smart Farming Advisor — AI-Powered Advisory System"
    },
    mr: {
        nav_brand:"स्मार्ट शेती सल्लागार", nav_home:"🏠 होम", nav_crop:"🌱 पीक", nav_pest:"🐛 कीड", nav_weather:"🌤️ हवामान", nav_market:"💰 बाजार", nav_report:"📊 अहवाल",
        hero_title:'<span class="gradient-text">स्मार्ट शेती</span><br>सल्लागार प्रणाली',
        hero_subtitle:"AI च्या सहाय्याने तुमची शेती सुधारा. पीक सल्ला, कीड ओळख, हवामान अलर्ट आणि बाजार भाव — सर्व एकाच ठिकाणी.",
        stat_crops:"पिके", stat_pests:"रोग ओळख", stat_accuracy:"अचूकता",
        card_crop_title:"पीक सल्ला", card_crop_desc:"माती आणि हवामानानुसार सर्वोत्तम पीक निवडा",
        card_pest_title:"कीड ओळख", card_pest_desc:"पानाच्या फोटोवरून रोग ओळखा आणि उपचार मिळवा",
        card_weather_title:"हवामान अलर्ट", card_weather_desc:"५ दिवसांचा अंदाज आणि शेती सल्ला",
        card_market_title:"बाजार भाव", card_market_desc:"मंडीचे ताजे भाव जाणून घ्या",
        section_crop_title:'🌾 <span class="gradient-text">पीक सल्ला</span> — AI शिफारस',
        section_crop_desc:"तुमची माती आणि हवामानाची माहिती द्या, AI सर्वोत्तम पीक सांगेल",
        section_pest_title:'🐛 <span class="gradient-text">कीड ओळख</span> — AI विश्लेषण',
        section_pest_desc:"पानाचा फोटो अपलोड करा, AI रोग आणि उपचार सांगेल",
        section_weather_title:'🌤️ <span class="gradient-text">हवामान अलर्ट</span> — शेती बुद्धिमत्ता',
        section_weather_desc:"तुमच्या शहराचे हवामान आणि शेती सल्ला मिळवा",
        section_market_title:'💰 <span class="gradient-text">बाजार भाव</span> — मंडी बुद्धिमत्ता',
        section_market_desc:"मंडीचे ताजे भाव जाणून घ्या आणि सर्वोत्तम दर मिळवा",
        section_report_title:'📊 <span class="gradient-text">माझा अहवाल</span> — शेती विश्लेषण',
        section_report_desc:"तुमच्या सर्व पीक सल्ल्यांचा अहवाल पहा आणि डाउनलोड करा",
        label_n:"🧪 नत्र (N)", label_p:"🧪 स्फुरद (P)", label_k:"🧪 पालाश (K)",
        label_temp:"🌡️ तापमान (°C)", label_humidity:"💧 आर्द्रता (%)", label_ph:"⚗️ pH मूल्य", label_rainfall:"🌧️ पाऊस (mm)",
        btn_crop:"🌾 पीक सल्ला मिळवा", label_recommended:"✅ शिफारस केलेली पिके",
        upload_text:"फोटो इथे ड्रॅग करा किंवा क्लिक करा", btn_detect:"🔍 रोग ओळखा", btn_clear_image:"🗑️ दुसरा फोटो निवडा",
        treatment_label:"💊 उपचार:", quick_cities:"⚡ लवकर निवडा:",
        search_city:"शहराचे नाव लिहा (उदा. Nashik, Pune)", btn_weather:"🔍 हवामान पहा",
        label_humidity_short:"आर्द्रता", label_wind:"वारा", label_feels:"अनुभव",
        label_forecast:"📅 ५-दिवसांचा अंदाज", btn_market:"💰 भाव पहा",
        best_price_badge:"🏆 सर्वोत्तम भाव", table_mandi:"मंडी", table_min:"किमान ₹", table_max:"कमाल ₹", table_model:"मॉडल ₹",
        crop_onion:"🧅 कांदा", crop_tomato:"🍅 टोमॅटो", crop_potato:"🥔 बटाटा", crop_wheat:"🌾 गहू", crop_rice:"🍚 तांदूळ",
        crop_soyabean:"🫘 सोयाबीन", crop_cotton:"🌿 कापूस", crop_maize:"🌽 मका", crop_gram:"🫘 हरभरा",
        crop_sugarcane:"🎋 ऊस", crop_groundnut:"🥜 भुईमूग", crop_banana:"🍌 केळी",
        per_quintal:"प्रति क्विंटल",
        btn_login:"🔑 लॉगिन", btn_download_report:"📥 अहवाल डाउनलोड करा",
        btn_refresh_report:"🔄 अहवाल अपडेट करा", btn_download_full_report:"📥 पूर्ण अहवाल डाउनलोड करा",
        btn_go_crop:"🌾 पीक सल्ला मिळवा",
        report_login_needed:"अहवाल पाहण्यासाठी लॉगिन करा",
        report_login_msg:"लॉगिन केल्यानंतर तुमचे सर्व पीक सल्ला अहवाल इथे दिसतील",
        report_empty:"अद्याप कोणताही पीक सल्ला नाही. पीक विभागात जाऊन सल्ला घ्या!",
        auth_login_title:"लॉगिन करा", auth_login_desc:"तुमचे खाते ऍक्सेस करा",
        auth_register_title:"नवीन खाते", auth_register_desc:"मोफत खाते तयार करा",
        auth_phone:"📱 फोन नंबर", auth_password:"🔒 पासवर्ड", auth_name:"👤 पूर्ण नाव",
        auth_email:"📧 ईमेल (पर्यायी)", auth_location:"📍 शहर", auth_state:"🏛️ राज्य",
        auth_login_btn:"🔑 लॉगिन करा", auth_register_btn:"✅ खाते तयार करा",
        auth_no_account:'खाते नाही? <a href="#" onclick="showTab(\'register\')">नवीन तयार करा</a>',
        auth_has_account:'आधीच खाते आहे? <a href="#" onclick="showTab(\'login\')">लॉगिन करा</a>',
        footer_title:"🌾 स्मार्ट शेती सल्लागार — AI-Powered Advisory System"
    }
};

const HTML_KEYS = new Set(['hero_title','section_crop_title','section_pest_title','section_weather_title','section_market_title','section_report_title','auth_no_account','auth_has_account']);

function switchLanguage(lang) {
    const dict = translations[lang] || translations.hi;
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (dict[key]) {
            if (HTML_KEYS.has(key)) el.innerHTML = dict[key];
            else el.textContent = dict[key];
        }
    });
    document.querySelectorAll('option[data-i18n]').forEach(opt => {
        const key = opt.getAttribute('data-i18n');
        if (dict[key]) opt.textContent = dict[key];
    });
    const cityInput = document.getElementById('cityInput');
    if (cityInput && dict.search_city) cityInput.placeholder = dict.search_city;
    document.body.style.fontFamily = lang === 'en' ? 'var(--font-main)' : 'var(--font-hindi)';
    document.documentElement.lang = lang;
}

// ===== KEYBOARD =====
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        if (document.getElementById('authModal').style.display === 'flex') closeAuthModal();
        else showSection('home');
    }
});

// ===== INIT =====
document.addEventListener('DOMContentLoaded', () => {
    switchLanguage(document.getElementById('languageSelect').value);
    showSection('home');
    initSliders();
    setTimeout(animateCounters, 800);
    checkAuth();
    console.log('🌾 Smart Farming Advisory System ready!');
});
