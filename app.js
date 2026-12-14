"use strict";

const STORAGE_KEY = "nexora-state-v1";
const ROOT_ID = "8969194995";
const ROOT_PHONE = "991162257";
const translations = {
  en: {
    language: "Language", logout: "Log out", welcome: "Your community, in one place.",
    chooseLanguage: "Choose a language to continue.", communityHub: "COMMUNITY HUB",
    heroTitle: "Make your next move count.", heroSubtitle: "Manage your profile, explore coin packages, and join the auction.",
    featureProfiles: "Profiles & community", featureCoins: "Coins & packages", featureAuctions: "Live-style auctions",
    memberAccess: "MEMBER ACCESS", login: "Log in", register: "Create account",
    nickname: "Nickname", userId: "Your ID", phone: "Phone number",
    cardNumberOptional: "Card number (optional)", continue: "Continue",
    privacyNote: "Demo only: never enter real payment details. Card numbers are not saved.",
    overview: "YOUR OVERVIEW", hello: "Hello", dashboardSubtitle: "Your NEXORA space is ready.",
    coinBalance: "Coin balance", directory: "DIRECTORY", userInfoLookup: "User info lookup",
    lookupId: "Look up a profile by ID", lookupHint: "Enter an ID to see a member profile.",
    controlCenter: "CONTROL CENTER", adminControls: "Admin controls", addAdmin: "Add an admin",
    avatarUrl: "Avatar URL", adminOwnership: "Admin ownership", transferToId: "Transfer ownership to ID",
    transferOwnership: "Transfer ownership", stepDownHint: "Stepping down removes your admin access. The owner must transfer ownership first.",
    stepDown: "Step down from admin", activityLog: "Activity log",
    auditHint: "Recent platform activity, stored in this browser.", getMore: "GET MORE",
    coinPackages: "Coin packages", createPackage: "Create package", savePackage: "Save package",
    noPackages: "No packages yet.", placeYourBid: "PLACE YOUR BID", auction: "Auction",
    addLot: "Add auction lot", saveLot: "Save lot", noLots: "No auction lots yet.",
    yourData: "YOUR DATA", dataPortability: "Data portability",
    dataHint: "Export or restore this browser's demo data.", exportJson: "Export JSON",
    importJson: "Import JSON", demoDisclaimer: "NEXORA is a static demo. Data and permissions are only stored in this browser; do not enter sensitive information."
  },
  uz: {
    language: "Til", logout: "Chiqish", welcome: "Hamjamiyatingiz — bir joyda.",
    chooseLanguage: "Davom etish uchun tilni tanlang.", communityHub: "HAMJAMIYAT",
    heroTitle: "Keyingi qadamingizni muhim qiling.", heroSubtitle: "Profilingizni boshqaring, tanga paketlarini ko‘ring va auksionda qatnashing.",
    featureProfiles: "Profil va hamjamiyat", featureCoins: "Tangalar va paketlar", featureAuctions: "Jonli auksionlar",
    memberAccess: "A'ZOLAR KIRISHI", login: "Kirish", register: "Hisob yaratish",
    nickname: "Taxallus", userId: "ID raqamingiz", phone: "Telefon raqami",
    cardNumberOptional: "Karta raqami (ixtiyoriy)", continue: "Davom etish",
    privacyNote: "Demo: haqiqiy to‘lov ma'lumotlarini kiritmang. Karta raqamlari saqlanmaydi.",
    overview: "UMUMIY KO‘RINISH", hello: "Salom", dashboardSubtitle: "NEXORA sahifangiz tayyor.",
    coinBalance: "Tanga balansi", directory: "RO‘YXAT", userInfoLookup: "Foydalanuvchi ma'lumoti",
    lookupId: "ID orqali profilni qidiring", lookupHint: "Profilni ko‘rish uchun ID kiriting.",
    controlCenter: "BOSHQARUV", adminControls: "Admin boshqaruvi", addAdmin: "Admin qo‘shish",
    avatarUrl: "Avatar URL", adminOwnership: "Admin egaligi", transferToId: "Egalikni ID ga topshirish",
    transferOwnership: "Egalikni topshirish", stepDownHint: "Adminlikdan chiqish huquqni olib tashlaydi. Egasi avval egalikni topshirishi kerak.",
    stepDown: "Adminlikdan chiqish", activityLog: "Faoliyat jurnali",
    auditHint: "Brauzerda saqlangan so‘nggi faoliyat.", getMore: "KO‘PROQ OLING",
    coinPackages: "Tanga paketlari", createPackage: "Paket yaratish", savePackage: "Paketni saqlash",
    noPackages: "Hozircha paket yo‘q.", placeYourBid: "TAKLIF BERING", auction: "Auksion",
    addLot: "Auksion loti qo‘shish", saveLot: "Lotni saqlash", noLots: "Hozircha auksion lotlari yo‘q.",
    yourData: "MA'LUMOTLARINGIZ", dataPortability: "Ma'lumotlarni boshqarish",
    dataHint: "Ushbu brauzer demo ma'lumotlarini eksport yoki tiklash.", exportJson: "JSON eksport",
    importJson: "JSON import", demoDisclaimer: "NEXORA — statik demo. Ma'lumotlar va huquqlar faqat ushbu brauzerda saqlanadi; maxfiy ma'lumot kiritmang."
  },
  ru: {
    language: "Язык", logout: "Выйти", welcome: "Ваше сообщество — в одном месте.",
    chooseLanguage: "Выберите язык, чтобы продолжить.", communityHub: "СООБЩЕСТВО",
    heroTitle: "Пусть ваш следующий шаг будет важным.", heroSubtitle: "Управляйте профилем, просматривайте пакеты монет и участвуйте в аукционе.",
    featureProfiles: "Профили и сообщество", featureCoins: "Монеты и пакеты", featureAuctions: "Аукционы",
    memberAccess: "ДОСТУП УЧАСТНИКА", login: "Войти", register: "Создать аккаунт",
    nickname: "Никнейм", userId: "Ваш ID", phone: "Номер телефона",
    cardNumberOptional: "Номер карты (необязательно)", continue: "Продолжить",
    privacyNote: "Демо: не вводите настоящие платёжные данные. Номера карт не сохраняются.",
    overview: "ВАШ ОБЗОР", hello: "Здравствуйте", dashboardSubtitle: "Ваше пространство NEXORA готово.",
    coinBalance: "Баланс монет", directory: "СПРАВОЧНИК", userInfoLookup: "Информация о пользователе",
    lookupId: "Найти профиль по ID", lookupHint: "Введите ID, чтобы увидеть профиль.",
    controlCenter: "УПРАВЛЕНИЕ", adminControls: "Панель администратора", addAdmin: "Добавить администратора",
    avatarUrl: "Ссылка на аватар", adminOwnership: "Владелец администратора", transferToId: "Передать права владельцу ID",
    transferOwnership: "Передать права владельца", stepDownHint: "Отказ удалит права администратора. Владелец должен сначала передать права.",
    stepDown: "Отказаться от прав", activityLog: "Журнал действий",
    auditHint: "Последние действия, сохранённые в этом браузере.", getMore: "ПОЛУЧИТЕ БОЛЬШЕ",
    coinPackages: "Пакеты монет", createPackage: "Создать пакет", savePackage: "Сохранить пакет",
    noPackages: "Пакетов пока нет.", placeYourBid: "СДЕЛАЙТЕ СТАВКУ", auction: "Аукцион",
    addLot: "Добавить лот", saveLot: "Сохранить лот", noLots: "Лотов пока нет.",
    yourData: "ВАШИ ДАННЫЕ", dataPortability: "Перенос данных",
    dataHint: "Экспорт или восстановление демо-данных этого браузера.", exportJson: "Экспорт JSON",
    importJson: "Импорт JSON", demoDisclaimer: "NEXORA — статическое демо. Данные и права хранятся только в этом браузере; не вводите конфиденциальную информацию."
  }
};

function initialState() {
  return {
    users: [{
      id: ROOT_ID, nickname: "root", phone: ROOT_PHONE, role: "ADMIN",
      avatar: "", coins: 0, createdAt: new Date().toISOString()
    }],
    ownerId: ROOT_ID,
    currentUserId: null,
    packages: [],
    lots: [],
    audit: [{ at: new Date().toISOString(), text: "NEXORA demo initialized." }]
  };
}

function loadState() {
  try {
    const stored = JSON.parse(localStorage.getItem(STORAGE_KEY));
    if (stored && Array.isArray(stored.users) && Array.isArray(stored.audit)) {
      return { ...initialState(), ...stored, packages: Array.isArray(stored.packages) ? stored.packages : [], lots: Array.isArray(stored.lots) ? stored.lots : [] };
    }
  } catch (error) {
    console.warn("NEXORA state could not be loaded; starting with a fresh demo.", error);
  }
  return initialState();
}

let state = loadState();
let language = localStorage.getItem("nexora-language") || "";
let authMode = "login";
let toastTimer;

const $ = (selector) => document.querySelector(selector);
const languageScreen = $("#language-screen");
const authScreen = $("#auth-screen");
const appScreen = $("#app-screen");
const authForm = $("#auth-form");

function saveState() {
  localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function logActivity(text) {
  state.audit.unshift({ at: new Date().toISOString(), text });
  state.audit = state.audit.slice(0, 250);
  saveState();
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (character) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  })[character]);
}

function setLanguage(nextLanguage) {
  language = translations[nextLanguage] ? nextLanguage : "en";
  localStorage.setItem("nexora-language", language);
  document.documentElement.lang = language;
  $("#header-language").value = language;
  document.querySelectorAll("[data-i18n]").forEach((element) => {
    const text = translations[language][element.dataset.i18n];
    if (text) element.textContent = text;
  });
  showScreen();
}

function showScreen() {
  const loggedIn = state.users.some((user) => user.id === state.currentUserId);
  languageScreen.classList.toggle("hidden", Boolean(language));
  authScreen.classList.toggle("hidden", !language || loggedIn);
  appScreen.classList.toggle("hidden", !language || !loggedIn);
  $("#logout-button").classList.toggle("hidden", !loggedIn);
  if (loggedIn) renderApp();
}

function normalizePhone(value) {
  let digits = String(value).replace(/\D/g, "");
  if (digits.startsWith("998") && digits.length === 12) digits = digits.slice(3);
  return digits;
}

function formatPhoneInput(value) {
  const digits = normalizePhone(value).slice(0, 9);
  return [digits.slice(0, 2), digits.slice(2, 5), digits.slice(5, 7), digits.slice(7, 9)].filter(Boolean).join(" ");
}

function luhnValid(number) {
  let sum = 0;
  let doubleDigit = false;
  for (let index = number.length - 1; index >= 0; index -= 1) {
    let digit = Number(number[index]);
    if (doubleDigit) {
      digit *= 2;
      if (digit > 9) digit -= 9;
    }
    sum += digit;
    doubleDigit = !doubleDigit;
  }
  return sum % 10 === 0;
}

function cardBrand(number) {
  if (/^8600/.test(number)) return "Uzcard";
  if (/^9860/.test(number)) return "Humo";
  if (/^4/.test(number)) return "Visa";
  const firstTwo = Number(number.slice(0, 2));
  const firstFour = Number(number.slice(0, 4));
  if ((firstTwo >= 51 && firstTwo <= 55) || (firstFour >= 2221 && firstFour <= 2720)) return "Mastercard";
  return "";
}

function formatCardInput(value) {
  const digits = value.replace(/\D/g, "").slice(0, 19);
  return digits.match(/.{1,4}/g)?.join(" ") || "";
}

function updateCardStatus() {
  const field = $("#auth-card");
  const status = $("#card-status");
  const number = field.value.replace(/\D/g, "");
  status.classList.remove("valid", "invalid");
  if (!number) {
    status.textContent = "";
    return;
  }
  const brand = cardBrand(number);
  if (number.length >= 13 && number.length <= 19 && luhnValid(number)) {
    status.textContent = `${brand || "Card"} · ${language === "ru" ? "номер действителен" : language === "uz" ? "raqam to‘g‘ri" : "valid number"}`;
    status.classList.add("valid");
  } else {
    status.textContent = `${brand ? `${brand} · ` : ""}${language === "ru" ? "проверьте номер" : language === "uz" ? "raqamni tekshiring" : "check number"}`;
    status.classList.add("invalid");
  }
}

function setAuthMode(mode) {
  authMode = mode;
  const registering = mode === "register";
  $("#auth-title").textContent = translations[language || "en"][registering ? "register" : "login"];
  $("#login-tab").classList.toggle("active", !registering);
  $("#register-tab").classList.toggle("active", registering);
  $("#login-tab").setAttribute("aria-selected", String(!registering));
  $("#register-tab").setAttribute("aria-selected", String(registering));
  $("#card-field").classList.toggle("hidden", !registering);
  $("#auth-nickname").required = registering;
  $("#auth-card").value = "";
  $("#card-status").textContent = "";
  $("#auth-message").textContent = "";
}

function currentUser() {
  return state.users.find((user) => user.id === state.currentUserId);
}

function isAdmin(user) {
  return Boolean(user && user.role === "ADMIN");
}

function authSubmit(event) {
  event.preventDefault();
  const nickname = $("#auth-nickname").value.trim().replace(/^@/, "");
  const id = $("#auth-id").value.trim();
  const phone = normalizePhone($("#auth-phone").value);
  const card = $("#auth-card").value.replace(/\D/g, "");
  const message = $("#auth-message");
  message.classList.remove("error");

  if (!/^\d{6,20}$/.test(id)) return authError("Enter an ID with 6–20 digits.");
  if (!/^\d{9}$/.test(phone)) return authError("Enter a valid 9-digit Uzbekistan phone number.");
  if (authMode === "register" && !/^[\p{L}\p{N}_.-]{2,24}$/u.test(nickname)) return authError("Nickname must be 2–24 letters, numbers, dots, dashes, or underscores.");
  if (card && !(card.length >= 13 && card.length <= 19 && luhnValid(card))) return authError("Check the card number before continuing.");

  const existing = state.users.find((user) => user.id === id);
  const isRootLogin = id === ROOT_ID && phone === ROOT_PHONE;
  if (authMode === "register") {
    if (state.users.some((user) => user.id !== id && user.nickname.toLowerCase() === nickname.toLowerCase())) return authError("That nickname is already in use.");
    if (existing && !isRootLogin) return authError("That ID is already registered. Log in instead.");
    if (existing) {
      existing.nickname = nickname;
      existing.phone = phone;
      existing.role = "ADMIN";
      state.ownerId = id;
      state.currentUserId = id;
      logActivity(`${displayName(existing)} completed root admin registration.`);
    } else {
      const user = { id, nickname, phone, role: isRootLogin ? "ADMIN" : "USER", avatar: "", coins: 0, createdAt: new Date().toISOString() };
      state.users.push(user);
      if (isRootLogin) state.ownerId = id;
      state.currentUserId = id;
      logActivity(`${displayName(user)} registered${isRootLogin ? " as root admin" : ""}.`);
    }
  } else {
    if (!existing || normalizePhone(existing.phone) !== phone) return authError("ID and phone number do not match a profile.");
    if (id === ROOT_ID && phone === ROOT_PHONE && existing.role !== "ADMIN") {
      existing.role = "ADMIN";
      state.ownerId = id;
    }
    if (nickname && nickname.toLowerCase() !== existing.nickname.toLowerCase()) return authError("Nickname does not match this ID.");
    state.currentUserId = id;
    logActivity(`${displayName(existing)} logged in.`);
  }
  saveState();
  $("#auth-card").value = "";
  showScreen();
}

function authError(text) {
  const message = $("#auth-message");
  message.textContent = text;
  message.classList.add("error");
}

function displayName(user) {
  return `@${user.nickname}`;
}

function renderApp() {
  const user = currentUser();
  if (!user) return;
  $("#greeting-name").textContent = `@${user.nickname}`;
  $("#coin-balance").textContent = Number(user.coins || 0).toLocaleString();
  const admin = isAdmin(user);
  $("#admin-section").classList.toggle("hidden", !admin);
  document.querySelectorAll(".admin-only").forEach((element) => element.classList.toggle("hidden", !admin));
  renderLookup($("#lookup-id").value);
  renderAudit();
  renderPackages();
  renderLots();
}

function renderLookup(idValue) {
  const target = $("#lookup-result");
  const id = String(idValue || "").trim();
  if (!id) {
    target.className = "lookup-result muted";
    target.textContent = translations[language].lookupHint;
    return;
  }
  const user = state.users.find((entry) => entry.id === id);
  if (!user) {
    target.className = "lookup-result muted";
    target.textContent = language === "ru" ? "Профиль с таким ID не найден." : language === "uz" ? "Bu ID bilan profil topilmadi." : "No profile found for that ID.";
    return;
  }
  const role = user.role === "ADMIN" ? "ADMIN" : "USER";
  const avatar = user.avatar && safeImageUrl(user.avatar)
    ? `<img class="avatar" src="${escapeHtml(user.avatar)}" alt="">`
    : `<div class="avatar avatar-fallback" aria-hidden="true">${escapeHtml(user.nickname.slice(0, 1).toUpperCase())}</div>`;
  target.className = "lookup-result";
  target.innerHTML = `<div class="profile-result">${avatar}<div><div class="profile-name">@${escapeHtml(user.nickname)} <span class="role-badge">${role}</span></div><div class="profile-meta">ID ${escapeHtml(user.id)} · +998 ${escapeHtml(formatPhoneInput(user.phone))}<br>${escapeHtml(String(user.coins || 0))} coins</div></div></div>`;
}

function safeImageUrl(value) {
  try {
    const url = new URL(value);
    return url.protocol === "https:" || url.protocol === "http:";
  } catch {
    return false;
  }
}

function renderAudit() {
  const list = $("#audit-log");
  list.replaceChildren();
  state.audit.slice(0, 60).forEach((entry) => {
    const item = document.createElement("li");
    const text = document.createElement("span");
    const time = document.createElement("time");
    text.textContent = entry.text;
    const date = new Date(entry.at);
    time.dateTime = Number.isNaN(date.getTime()) ? "" : date.toISOString();
    time.textContent = Number.isNaN(date.getTime()) ? "" : date.toLocaleString();
    item.append(text, time);
    list.append(item);
  });
}

function renderPackages() {
  const container = $("#packages-list");
  container.replaceChildren();
  container.classList.toggle("empty-state", state.packages.length === 0);
  if (!state.packages.length) {
    container.textContent = translations[language].noPackages;
    return;
  }
  state.packages.forEach((pack) => {
    const card = document.createElement("article");
    card.className = "item-card";
    card.innerHTML = `<h3>${escapeHtml(pack.name)}</h3><p>${Number(pack.coins).toLocaleString()} coins</p><div class="item-price"><span>${Number(pack.price).toLocaleString()} demo units</span></div>`;
    const button = document.createElement("button");
    button.className = "button button-primary";
    button.type = "button";
    button.textContent = language === "ru" ? "Получить демо-пакет" : language === "uz" ? "Demo paketni olish" : "Claim demo package";
    button.addEventListener("click", () => claimPackage(pack.id));
    card.append(button);
    container.append(card);
  });
}

function renderLots() {
  const container = $("#auction-list");
  container.replaceChildren();
  container.classList.toggle("empty-state", state.lots.length === 0);
  if (!state.lots.length) {
    container.textContent = translations[language].noLots;
    return;
  }
  state.lots.forEach((lot) => {
    const card = document.createElement("article");
    card.className = "item-card";
    card.innerHTML = `<h3>${escapeHtml(lot.name)}</h3><p>${escapeHtml(lot.description || "")}</p><div class="item-price"><span>${Number(lot.currentBid).toLocaleString()} coins</span><span>${lot.highestBidder ? `@${escapeHtml(lot.highestBidder)}` : "Starting bid"}</span></div>`;
    const button = document.createElement("button");
    button.className = "button button-secondary";
    button.type = "button";
    button.textContent = language === "ru" ? "Сделать ставку" : language === "uz" ? "Taklif berish" : "Place a bid";
    button.addEventListener("click", () => placeBid(lot.id));
    card.append(button);
    container.append(card);
  });
}

function claimPackage(packageId) {
  const pack = state.packages.find((entry) => entry.id === packageId);
  const user = currentUser();
  if (!pack || !user) return;
  user.coins = Number(user.coins || 0) + Number(pack.coins);
  logActivity(`${displayName(user)} claimed ${pack.name} (+${pack.coins} coins, demo).`);
  renderApp();
  showToast(language === "ru" ? "Демо-пакет начислен." : language === "uz" ? "Demo paket hisobga qo‘shildi." : "Demo package claimed.");
}

function placeBid(lotId) {
  const lot = state.lots.find((entry) => entry.id === lotId);
  const user = currentUser();
  if (!lot || !user) return;
  const minimum = Number(lot.currentBid) + 1;
  const raw = window.prompt(`${language === "ru" ? "Минимальная ставка" : language === "uz" ? "Eng kam taklif" : "Minimum bid"}: ${minimum} coins`);
  if (raw === null) return;
  const amount = Number(raw);
  if (!Number.isSafeInteger(amount) || amount < minimum) return showToast("Bid must be a whole number above the current bid.");
  if (amount > Number(user.coins || 0)) return showToast("Not enough coins. Claim a demo package first.");
  const priorBidder = state.users.find((entry) => entry.id === lot.highestBidderId);
  if (priorBidder) priorBidder.coins = Number(priorBidder.coins || 0) + Number(lot.currentBid);
  user.coins -= amount;
  lot.currentBid = amount;
  lot.highestBidderId = user.id;
  lot.highestBidder = user.nickname;
  logActivity(`${displayName(user)} placed a ${amount}-coin bid on ${lot.name}.`);
  renderApp();
}

function renderAdminAction() {
  if (!isAdmin(currentUser())) {
    showToast("Admin access required.");
    return true;
  }
  return false;
}

$("#header-language").addEventListener("change", (event) => setLanguage(event.target.value));
document.querySelectorAll("[data-language]").forEach((button) => {
  button.addEventListener("click", () => setLanguage(button.dataset.language));
});
$("#login-tab").addEventListener("click", () => setAuthMode("login"));
$("#register-tab").addEventListener("click", () => setAuthMode("register"));
authForm.addEventListener("submit", authSubmit);
$("#auth-phone").addEventListener("input", (event) => { event.target.value = formatPhoneInput(event.target.value); });
$("#auth-id").addEventListener("input", (event) => { event.target.value = event.target.value.replace(/\D/g, "").slice(0, 20); });
$("#auth-card").addEventListener("input", (event) => {
  event.target.value = formatCardInput(event.target.value);
  updateCardStatus();
});
$("#lookup-id").addEventListener("input", (event) => {
  event.target.value = event.target.value.replace(/\D/g, "").slice(0, 20);
  renderLookup(event.target.value);
});
$("#logout-button").addEventListener("click", () => {
  const user = currentUser();
  if (user) logActivity(`${displayName(user)} logged out.`);
  state.currentUserId = null;
  saveState();
  setAuthMode("login");
  showScreen();
});

$("#admin-form").addEventListener("submit", (event) => {
  event.preventDefault();
  if (renderAdminAction()) return;
  const id = $("#new-admin-id").value.trim();
  const nickname = $("#new-admin-name").value.trim().replace(/^@/, "");
  const phone = normalizePhone($("#new-admin-phone").value);
  const avatar = $("#new-admin-avatar").value.trim();
  if (!/^\d{6,20}$/.test(id) || !/^[\p{L}\p{N}_.-]{2,24}$/u.test(nickname) || !/^\d{9}$/.test(phone)) return showToast("Enter a valid ID, nickname, and 9-digit phone.");
  if (avatar && !safeImageUrl(avatar)) return showToast("Avatar URL must use HTTP or HTTPS.");
  let target = state.users.find((entry) => entry.id === id);
  if (target) {
    target.role = "ADMIN";
    target.nickname = nickname;
    target.phone = phone;
    target.avatar = avatar;
  } else {
    target = { id, nickname, phone, role: "ADMIN", avatar, coins: 0, createdAt: new Date().toISOString() };
    state.users.push(target);
  }
  logActivity(`${displayName(currentUser())} added ${displayName(target)} as an admin.`);
  event.target.reset();
  renderApp();
});

$("#step-down-button").addEventListener("click", () => {
  const user = currentUser();
  if (!isAdmin(user)) return;
  if (state.ownerId === user.id) return showToast("Transfer ownership before stepping down.");
  if (!window.confirm("Remove your admin rights?")) return;
  user.role = "USER";
  logActivity(`${displayName(user)} stepped down from admin.`);
  renderApp();
});

$("#transfer-button").addEventListener("click", () => {
  const user = currentUser();
  if (!isAdmin(user)) return;
  if (state.ownerId !== user.id) return showToast("Only the current owner can transfer ownership.");
  const targetId = $("#transfer-id").value.trim();
  const target = state.users.find((entry) => entry.id === targetId);
  if (!target || target.id === user.id) return showToast("Enter a different existing user ID.");
  if (!window.confirm(`Transfer admin ownership to @${target.nickname}? Your admin rights will be removed.`)) return;
  target.role = "ADMIN";
  user.role = "USER";
  state.ownerId = target.id;
  logActivity(`${displayName(user)} transferred admin ownership to ${displayName(target)}.`);
  $("#transfer-id").value = "";
  renderApp();
});

$("#toggle-package-form").addEventListener("click", () => $("#package-form").classList.toggle("hidden"));
$("#package-form").addEventListener("submit", (event) => {
  event.preventDefault();
  if (renderAdminAction()) return;
  const name = $("#package-name").value.trim();
  const coins = Number($("#package-coins").value);
  const price = Number($("#package-price").value);
  if (!name || !Number.isSafeInteger(coins) || coins < 1 || !Number.isSafeInteger(price) || price < 0) return showToast("Enter a name, whole-number coins, and a valid demo price.");
  const pack = { id: crypto.randomUUID(), name, coins, price };
  state.packages.push(pack);
  logActivity(`${displayName(currentUser())} created package ${name} (${coins} coins).`);
  event.target.reset();
  event.target.classList.add("hidden");
  renderApp();
});

$("#toggle-auction-form").addEventListener("click", () => $("#auction-form").classList.toggle("hidden"));
$("#auction-form").addEventListener("submit", (event) => {
  event.preventDefault();
  if (renderAdminAction()) return;
  const name = $("#lot-name").value.trim();
  const description = $("#lot-description").value.trim();
  const startingBid = Number($("#lot-starting-bid").value);
  if (!name || !Number.isSafeInteger(startingBid) || startingBid < 1) return showToast("Enter a lot name and a whole-number starting bid.");
  state.lots.push({ id: crypto.randomUUID(), name, description, currentBid: startingBid, highestBidderId: null, highestBidder: "" });
  logActivity(`${displayName(currentUser())} added auction lot ${name}.`);
  event.target.reset();
  event.target.classList.add("hidden");
  renderApp();
});

$("#export-button").addEventListener("click", () => {
  const exportState = { ...state, currentUserId: null };
  const blob = new Blob([JSON.stringify(exportState, null, 2)], { type: "application/json" });
  const link = document.createElement("a");
  link.href = URL.createObjectURL(blob);
  link.download = "nexora-data.json";
  link.click();
  URL.revokeObjectURL(link.href);
  const user = currentUser();
  if (user) logActivity(`${displayName(user)} exported demo data.`);
  renderAudit();
});

$("#import-file").addEventListener("change", async (event) => {
  const file = event.target.files[0];
  if (!file) return;
  try {
    const imported = JSON.parse(await file.text());
    if (!imported || !Array.isArray(imported.users) || !Array.isArray(imported.audit) ||
        !Array.isArray(imported.packages) || !Array.isArray(imported.lots) ||
        !imported.users.every((user) => user && /^\d{6,20}$/.test(String(user.id)) && typeof user.nickname === "string" && ["ADMIN", "USER"].includes(user.role))) {
      throw new Error("The file does not match the NEXORA data format.");
    }
    if (!imported.users.some((user) => user.id === imported.ownerId && user.role === "ADMIN")) throw new Error("The data must include an admin owner.");
    state = { ...initialState(), ...imported, currentUserId: null };
    state.audit.unshift({ at: new Date().toISOString(), text: "Demo data imported." });
    saveState();
    showToast("Data imported. Log in to continue.");
    showScreen();
  } catch (error) {
    showToast(error.message || "Could not import that JSON file.");
  } finally {
    event.target.value = "";
  }
});

function showToast(message) {
  const toast = $("#toast");
  toast.textContent = message;
  toast.classList.add("visible");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("visible"), 3000);
}

if (language) setLanguage(language);
else showScreen();
if (state.currentUserId && !state.users.some((user) => user.id === state.currentUserId)) state.currentUserId = null;
setAuthMode("login");
showScreen();
