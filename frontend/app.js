import { api, ApiError, getToken, setToken, safeApiBase } from './api.js';

const LANGS = { en: 'English', ar: 'العربية', fr: 'Français', es: 'Español' };
const STRINGS = {
  en: { dashboard:'Dashboard', analysis:'Analysis', improvements:'Improvements', history:'Fix history', charts:'Charts', graph:'Dependency graph', scenarios:'Scenarios', tests:'Test runs', requirements:'Requirements', projects:'Projects', settings:'Settings', signout:'Sign out', signIn:'Sign in', signUp:'Create account', openConsole:'Open console', startFree:'Start free', mission:'MISSION CONTROL / CODE INTELLIGENCE', heroTitle:'See the next move before you change your code.', heroBody:'PROJECT ORACLE maps the architecture, finds risk, and turns a proposed change into clear implementation paths.', enter:'Enter mission control', explore:'Explore the signal', files:'Files', lines:'Lines', problems:'Problems', health:'Project health', runAnalysis:'Run analysis', noProject:'Select a project to begin', noAnalysis:'No analysis yet', createProject:'Create project', upload:'Upload ZIP', importGit:'Connect GitHub', newRequirement:'New requirement', suggest:'Suggest tests', runTests:'Run tests', save:'Save', cancel:'Cancel', loading:'Loading…', retry:'Try again', empty:'Nothing here yet', noRepo:'Add a repository before running analysis.', live:'Live API', liveAI:'Live AI', refresh:'Refresh', delete:'Delete', apply:'Apply fix', preview:'Preview fix', approve:'Approve', reject:'Reject', filter:'Filter', all:'All', title:'Title', description:'Description', priority:'Priority', language:'Language', provider:'Provider', model:'Model', connected:'Connected', unavailable:'Unavailable', signoutConfirm:'Sign out of this session?', back:'Back', create:'Create', details:'Details', close:'Close',menu:'Navigation',active:'Selected',missionOverview:'Mission overview',priorityFindings:'Priority findings',telemetry:'TELEMETRY',trajectory:'Analysis trajectory',requirementsTrace:'Requirements traceability',recentRuns:'Recent test runs',newProject:'New project',noFindings:'No findings match this filter',priorityEngine:'PRIORITY ENGINE / AI',getSuggestions:'Get suggestions',decisionLab:'DECISION LAB / AI',changeDescription:'Change description',suggestApproaches:'Suggest approaches',noScenarios:'No scenarios generated',verification:'VERIFICATION / SANDBOX',detectedFrameworks:'DETECTED FRAMEWORKS',sandboxStatus:'SANDBOX STATUS',runHistory:'Run history',selectNode:'Select a node',selectedNode:'SELECTED NODE',affectedFiles:'Affected files',severityDistribution:'Severity distribution',languageCoverage:'Language coverage',findingsOverTime:'Findings over time',changeLog:'CHANGE LOG / FIXES',allSessionFixes:'All session fixes',modelConfiguration:'MODEL CONFIGURATION',providerSignal:'Provider signal',testConnection:'Test connection',connection:'Connected',testCase:'test cases',approvedTests:'approved tests',priorityHigh:'Priority',noImpact:'No affected files',repositoryFiles:'Repository files',browseFiles:'Browse files',linkedTest:'Linked test ID',execution:'Latest execution',offline:'Server not available' },
  ar: { dashboard:'لوحة التحكم', analysis:'التحليل', improvements:'التحسينات', history:'سجل الإصلاحات', charts:'الرسوم', graph:'خريطة الاعتماديات', scenarios:'السيناريوهات', tests:'تشغيل الاختبارات', requirements:'المتطلبات', projects:'المشروعات', settings:'الإعدادات', signout:'تسجيل الخروج', signIn:'تسجيل الدخول', signUp:'إنشاء حساب', openConsole:'فتح وحدة التحكم', startFree:'ابدأ مجانًا', mission:'مركز القيادة / ذكاء الكود', heroTitle:'اعرف الخطوة التالية قبل أن تغيّر الكود.', heroBody:'يقوم ORACLE برسم بنية مشروعك، واكتشاف المخاطر، وتحويل التغيير المقترح إلى مسارات تنفيذ واضحة.', enter:'دخول مركز القيادة', explore:'استكشف الإشارة', files:'الملفات', lines:'الأسطر', problems:'المشكلات', health:'صحة المشروع', runAnalysis:'تشغيل التحليل', noProject:'اختر مشروعًا للبدء', noAnalysis:'لا يوجد تحليل بعد', createProject:'إنشاء مشروع', upload:'رفع ZIP', importGit:'استيراد من Git', newRequirement:'متطلب جديد', suggest:'اقتراح اختبارات', runTests:'تشغيل الاختبارات', save:'حفظ', cancel:'إلغاء', loading:'جارٍ التحميل…', retry:'حاول مرة أخرى', empty:'لا توجد بيانات بعد', noRepo:'أضف مستودعًا قبل تشغيل التحليل.', live:'واجهة حقيقية', liveAI:'ذكاء حي', refresh:'تحديث', delete:'حذف', apply:'تطبيق الإصلاح', preview:'معاينة الإصلاح', approve:'اعتماد', reject:'رفض', filter:'تصفية', all:'الكل', title:'العنوان', description:'الوصف', priority:'الأولوية', language:'اللغة', provider:'المزود', model:'النموذج', connected:'متصل', unavailable:'غير متاح', signoutConfirm:'هل تريد تسجيل الخروج؟', back:'رجوع', create:'إنشاء', details:'التفاصيل', close:'إغلاق',menu:'التنقل',active:'نشط',missionOverview:'نظرة عامة على المهمة',priorityFindings:'الملاحظات ذات الأولوية',telemetry:'القياسات',trajectory:'مسار التحليل',requirementsTrace:'تتبّع المتطلبات',recentRuns:'أحدث الاختبارات',newProject:'مشروع جديد',noFindings:'لا توجد ملاحظات تطابق التصفية',priorityEngine:'محرك الأولويات / الذكاء الاصطناعي',getSuggestions:'الحصول على اقتراحات',decisionLab:'مختبر القرار / الذكاء الاصطناعي',changeDescription:'وصف التغيير',suggestApproaches:'اقتراح مسارات',noScenarios:'لم تُنشأ سيناريوهات بعد',verification:'التحقق / البيئة المعزولة',detectedFrameworks:'أطر الاختبار المكتشفة',sandboxStatus:'حالة البيئة المعزولة',runHistory:'سجل التشغيل',selectNode:'اختر عقدة',selectedNode:'العقدة المحددة',affectedFiles:'الملفات المتأثرة',severityDistribution:'توزيع الخطورة',languageCoverage:'تغطية اللغات',findingsOverTime:'الملاحظات عبر الزمن',changeLog:'سجل التغييرات / الإصلاحات',allSessionFixes:'إصلاحات الجلسة',modelConfiguration:'إعداد النموذج',providerSignal:'حالة المزود',testConnection:'اختبار الاتصال',connection:'متصل',testCase:'حالة اختبار',approvedTests:'اختبارات معتمدة',priorityHigh:'الأولوية',noImpact:'لا توجد ملفات متأثرة',repositoryFiles:'ملفات المستودع',browseFiles:'استعراض الملفات',linkedTest:'معرّف الاختبار المرتبط',execution:'أحدث تنفيذ',offline:'الخادم غير متاح' },
  fr: { dashboard:'Tableau de bord', analysis:'Analyse', improvements:'Améliorations', history:'Historique', charts:'Graphiques', graph:'Graphe des dépendances', scenarios:'Scénarios', tests:'Tests', requirements:'Exigences', projects:'Projets', settings:'Paramètres', signout:'Déconnexion', signIn:'Connexion', signUp:'Créer un compte', openConsole:'Ouvrir la console', startFree:'Commencer', heroTitle:'Voyez le prochain mouvement avant de modifier votre code.', heroBody:'ORACLE cartographie l’architecture, détecte les risques et transforme un changement en options claires.', enter:'Entrer dans la console', explore:'Explorer le signal', files:'Fichiers', lines:'Lignes', problems:'Problèmes', health:'Santé du projet', runAnalysis:'Lancer l’analyse', noProject:'Sélectionnez un projet', noAnalysis:'Aucune analyse', createProject:'Créer un projet', upload:'Importer ZIP', importGit:'Importer Git', newRequirement:'Nouvelle exigence', suggest:'Suggérer des tests', runTests:'Lancer les tests', save:'Enregistrer', cancel:'Annuler', loading:'Chargement…', retry:'Réessayer', empty:'Rien ici', noRepo:'Ajoutez un dépôt avant l’analyse.', live:'API réelle', liveAI:'IA active', refresh:'Actualiser', delete:'Supprimer', apply:'Appliquer', preview:'Prévisualiser', approve:'Approuver', reject:'Rejeter', filter:'Filtrer', all:'Tous', title:'Titre', description:'Description', priority:'Priorité', language:'Langue', provider:'Fournisseur', model:'Modèle', connected:'Connecté', unavailable:'Indisponible', signoutConfirm:'Se déconnecter ?', back:'Retour', create:'Créer', details:'Détails', close:'Fermer',menu:'Navigation',active:'ACTIF',missionOverview:'Vue de mission',priorityFindings:'Constats prioritaires',telemetry:'TÉLÉMÉTRIE',trajectory:'Historique d’analyse',requirementsTrace:'Traçabilité des exigences',recentRuns:'Tests récents',newProject:'Nouveau projet',noFindings:'Aucun constat correspondant',priorityEngine:'MOTEUR DE PRIORITÉ / IA',getSuggestions:'Obtenir des suggestions',decisionLab:'LABORATOIRE DE DÉCISION / IA',changeDescription:'Description du changement',suggestApproaches:'Suggérer des approches',noScenarios:'Aucun scénario généré',verification:'VÉRIFICATION / SANDBOX',detectedFrameworks:'CADRES DÉTECTÉS',sandboxStatus:'ÉTAT DU SANDBOX',runHistory:'Historique des exécutions',selectNode:'Sélectionnez un nœud',selectedNode:'NŒUD SÉLECTIONNÉ',affectedFiles:'Fichiers affectés',severityDistribution:'Répartition des sévérités',languageCoverage:'Couverture des langages',findingsOverTime:'Constats dans le temps',changeLog:'JOURNAL / CORRECTIONS',allSessionFixes:'Corrections de la session',modelConfiguration:'CONFIGURATION DU MODÈLE',providerSignal:'État du fournisseur',testConnection:'Tester la connexion',connection:'Connecté',testCase:'cas de test',approvedTests:'tests approuvés',priorityHigh:'Priorité',noImpact:'Aucun fichier affecté',repositoryFiles:'Fichiers du dépôt',browseFiles:'Parcourir les fichiers',linkedTest:'ID du test lié',execution:'Dernière exécution',offline:'Serveur indisponible' },
  es: { dashboard:'Panel', analysis:'Análisis', improvements:'Mejoras', history:'Historial', charts:'Gráficos', graph:'Grafo de dependencias', scenarios:'Escenarios', tests:'Pruebas', requirements:'Requisitos', projects:'Proyectos', settings:'Configuración', signout:'Cerrar sesión', signIn:'Iniciar sesión', signUp:'Crear cuenta', openConsole:'Abrir consola', startFree:'Empezar', heroTitle:'Mira el siguiente paso antes de cambiar tu código.', heroBody:'ORACLE mapea la arquitectura, encuentra riesgos y convierte cambios en rutas claras.', enter:'Entrar a la consola', explore:'Explorar señal', files:'Archivos', lines:'Líneas', problems:'Problemas', health:'Salud del proyecto', runAnalysis:'Ejecutar análisis', noProject:'Selecciona un proyecto', noAnalysis:'Sin análisis', createProject:'Crear proyecto', upload:'Subir ZIP', importGit:'Importar Git', newRequirement:'Nuevo requisito', suggest:'Sugerir pruebas', runTests:'Ejecutar pruebas', save:'Guardar', cancel:'Cancelar', loading:'Cargando…', retry:'Intentar de nuevo', empty:'Aún no hay datos', noRepo:'Añade un repositorio antes del análisis.', live:'API real', liveAI:'IA activa', refresh:'Actualizar', delete:'Eliminar', apply:'Aplicar', preview:'Vista previa', approve:'Aprobar', reject:'Rechazar', filter:'Filtrar', all:'Todos', title:'Título', description:'Descripción', priority:'Prioridad', language:'Idioma', provider:'Proveedor', model:'Modelo', connected:'Conectado', unavailable:'No disponible', signoutConfirm:'¿Cerrar sesión?', back:'Atrás', create:'Crear', details:'Detalles', close:'Cerrar',menu:'Navegación',active:'ACTIVO',missionOverview:'Resumen de misión',priorityFindings:'Hallazgos prioritarios',telemetry:'TELEMETRÍA',trajectory:'Trayectoria del análisis',requirementsTrace:'Seguimiento de requisitos',recentRuns:'Pruebas recientes',newProject:'Nuevo proyecto',noFindings:'No hay hallazgos que coincidan',priorityEngine:'MOTOR DE PRIORIDADES / IA',getSuggestions:'Obtener sugerencias',decisionLab:'LABORATORIO DE DECISIONES / IA',changeDescription:'Descripción del cambio',suggestApproaches:'Sugerir enfoques',noScenarios:'Sin escenarios generados',verification:'VERIFICACIÓN / SANDBOX',detectedFrameworks:'MARCOS DETECTADOS',sandboxStatus:'ESTADO DEL SANDBOX',runHistory:'Historial de ejecuciones',selectNode:'Selecciona un nodo',selectedNode:'NODO SELECCIONADO',affectedFiles:'Archivos afectados',severityDistribution:'Distribución de gravedad',languageCoverage:'Cobertura de idiomas',findingsOverTime:'Hallazgos a lo largo del tiempo',changeLog:'REGISTRO / CORRECCIONES',allSessionFixes:'Todas las correcciones de sesión',modelConfiguration:'CONFIGURACIÓN DEL MODELO',providerSignal:'Estado del proveedor',testConnection:'Probar conexión',connection:'Conectado',testCase:'casos de prueba',approvedTests:'pruebas aprobadas',priorityHigh:'Prioridad',noImpact:'No hay archivos afectados',repositoryFiles:'Archivos del repositorio',browseFiles:'Explorar archivos',linkedTest:'ID de prueba vinculada',execution:'Última ejecución',offline:'Servidor no disponible' },
};

const ICONS = { download:'M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z',grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z', scan:'M4 4h6v2H6v4H4V4zm10 0h6v6h-2V6h-4V4zM4 14h2v4h4v2H4v-6zm14 0h2v6h-6v-2h4v-4z', orbit:'M12 2a10 10 0 1 0 10 10M12 6a6 6 0 1 0 6 6', spark:'M12 2l1.8 6.2L20 10l-6.2 1.8L12 18l-1.8-6.2L4 10l6.2-1.8L12 2z', graph:'M4 18V6m0 12h16M8 15l3-4 3 2 4-6', list:'M5 6h14M5 12h14M5 18h14M3 6h.01M3 12h.01M3 18h.01', flask:'M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4A2 2 0 0 0 19 18l-5-9V3M7 16h10', clipboard:'M9 5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2h-2M9 5a2 2 0 0 0 2 2h2a2 2 0 0 0 2-2M9 5a2 2 0 0 1 2-2h2a2 2 0 0 1 2 2m-6 7h6m-6 4h4', check:'M5 12l4 4L19 6', settings:'M12 3v3m0 12v3m9-9h-3M6 12H3m15.36-6.36-2.12 2.12M7.76 16.24l-2.12 2.12m12.72 0-2.12-2.12M7.76 7.76 5.64 5.64M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', plus:'M12 5v14M5 12h14', arrow:'M5 12h14m-6-6 6 6-6 6', upload:'M12 16V4m0 0L8 8m4-4 4 4M5 16v3h14v-3', trash:'M5 7h14m-9 4v6m4-6v6M9 7V4h6v3m-8 0 1 14h8l1-14', close:'M6 6l12 12M18 6 6 18', menu:'M4 6h16M4 12h16M4 18h16', info:'M12 16v-4m0-4h.01M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18' };
const icon = (name, cls='') => `<svg class="svg-icon ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[name] || ICONS.info}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const esc = (v='') => String(v).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[c]));
const t = (key) => STRINGS[state.lang]?.[key] || STRINGS.en[key] || key;
const path = () => window.location.pathname.replace(/\/$/, '') || '/';
const appPath = (name='') => `/app${name ? `/${name}` : ''}`;

const state = { lang: localStorage.getItem('oracle.lang') || 'en', user: null, projects: [], projectId: Number(sessionStorage.getItem('oracle.project') || 0) || null, project: null, loading: false, error: '', authUnavailable: false, analysis: null, analyses: [], dashboard: null, graph: null, requirements: [], traceability: [], scenarios: [], testPlan: null, testRuns: [], testPlans: [], activeTestPlanId: null, planGenerating: false, planCaseFilter: 'all', planCaseSearch: '', caseBusyId: null, improvementsData: null, improvementsFilter: 'all', improvementsGenerating: false, improvementBusyId: null, sandboxDiag: null, repairJob: null, diagLoading: false, testCreating: false, testActionBusy: {}, fixes: [], ai: null, filter: 'all', search: '', chartType: 'overview', chartSeverity: 'all', chartCategory: 'all', chartScanA: null, chartScanB: null, graphSearch: '', graphFilter: 'all', graphMode: '3d', selectedGraphNode: null };
let testPoll = null;
let repairPoll = null;
let pendingFix = null;
let fixPollTimer = null;
let activeFixTask = null;

function setLang(lang) { state.lang = LANGS[lang] ? lang : 'en'; localStorage.setItem('oracle.lang', state.lang); document.documentElement.lang = state.lang; document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr'; document.body.classList.toggle('rtl', state.lang === 'ar'); render(); }
function loadingView(label=t('loading')) { return `<div class="loading-row"><span class="spinner"></span>${esc(label)}</div>`; }
function emptyView(title=t('empty'), body='', action='', ico='orbit', cls='') { return `<div class="empty ${cls}"><div class="empty-symbol">${icon(ico)}</div><h3>${esc(title)}</h3><p class="tiny">${esc(body)}</p>${action}</div>`; }
function errorView(message=state.error) { return `<div class="alert">${esc(message)} <button class="btn btn-ghost btn-small" data-action="reload">${esc(t('retry'))}</button></div>`; }
function toast(message, kind='success') {
  const host = document.querySelector('#toasts');
  if (!host) return;
  const msg = String(message || '');
  const existing = Array.from(host.children).find((c) => c.dataset.msg === msg && c.classList.contains(kind));
  if (existing) existing.remove();
  while (host.children.length >= 3) host.firstElementChild?.remove();
  const el = document.createElement('div');
  el.className = `toast ${kind}`;
  el.dataset.msg = msg;
  const txt = document.createElement('span');
  txt.textContent = msg;
  const close = document.createElement('button');
  close.type = 'button';
  close.className = 'toast-close';
  close.setAttribute('aria-label', 'Dismiss');
  close.textContent = '×';
  close.addEventListener('click', () => el.remove());
  el.append(txt, close);
  host.append(el);
  setTimeout(() => { if (el.isConnected) el.remove(); }, 4200);
}
function setLoading(value) { state.loading = value; render(); }
function fmtDate(value) { if (!value) return '—'; try { return new Intl.DateTimeFormat(state.lang, { dateStyle:'medium', timeStyle:'short' }).format(new Date(value)); } catch { return String(value); } }
function severityBadge(severity) { return `<span class="badge ${esc(String(severity || 'info'))}">${esc(severity || 'info')}</span>`; }
function score(value) { return value == null ? '—' : Number(value).toFixed(1); }
function selectedProject() { return state.projects.find((p) => p.id === state.projectId) || state.project; }

async function loadUser() {
  if (!getToken()) return;
  try {
    state.user = await api.get('/auth/me');
    state.projects = await api.get('/projects/');
    state.projectId = state.projectId && state.projects.some((p) => p.id === state.projectId) ? state.projectId : state.projects[0]?.id || null;
    if (state.projectId) sessionStorage.setItem('oracle.project', String(state.projectId));
    state.authUnavailable = false;
    state.error = '';
  } catch (e) {
    state.user = null;
    if (e instanceof ApiError && e.status === 401) {
      setToken(null);
      state.authUnavailable = false;
    } else {
      state.authUnavailable = true;
      state.error = e.message;
    }
  }
}
async function loadProjectData() {
  if (!state.projectId) return;
  const id = state.projectId;
  state.project = state.projects.find((p) => p.id === id) || await api.get(`/projects/${id}`);
}
async function safeLoad(fn, fallback = null) {
  try {
    return await fn();
  } catch (e) {
    if (e?.name === 'AbortError') return fallback;
    if (e instanceof ApiError && e.status === 401) { setToken(null); state.user = null; }
    state.error = e.message;
    return fallback;
  }
}

function publicNav() { return `<div class="hero-nav"><a class="brand" href="/"><img src="/oracle.svg" alt=""/><span>PROJECT ORACLE<small>CODE INTELLIGENCE / 01</small></span></a><div class="top-actions"><select class="select-small" data-lang aria-label="${esc(t('language'))}">${Object.entries(LANGS).map(([k,v]) => `<option value="${k}" ${state.lang===k?'selected':''}>${v}</option>`).join('')}</select><a href="/login" class="btn btn-ghost">${icon('arrow')}${esc(t('signIn'))}</a></div></div>`; }
function scene() { return `<div class="scene" aria-label="Animated orbital mission scene"><div class="scene-readout">ORBITAL LINK / ONLINE</div><div class="orbit"><i class="satellite"></i></div><div class="orbit two"><i class="satellite"></i></div><div class="planet"></div><div class="scene-label">SIGNAL PATH · ARCHITECTURE FIELD</div></div>`; }

function renderLanding() { return `<main class="hero"><header>${publicNav()}</header><section class="hero-main"><div class="hero-copy"><div class="eyebrow">${esc(t('mission'))}</div><h1>${esc(t('heroTitle').split(' ').slice(0,-3).join(' '))} <span class="gradient-text">${esc(t('heroTitle').split(' ').slice(-3).join(' '))}</span></h1><p>${esc(t('heroBody'))}</p><div class="hero-actions"><a class="btn btn-primary" href="/signup">${icon('arrow')}${esc(t('startFree'))}</a><a class="btn btn-secondary" href="/login">${esc(t('openConsole'))}</a></div><div class="hero-meta"><span>● STATIC ANALYSIS</span><span>◎ IMPACT SCENARIOS</span><span>◇ TRACEABLE TESTS</span></div></div>${scene()}</section></main><section class="feature-grid grid grid-3"><article class="panel feature-card"><div class="metric-icon">${icon('scan')}</div><div class="panel-kicker">01 / MAP</div><h2 class="panel-title">Architecture, in focus.</h2><p>Understand files, dependencies, hot spots, and impact paths from one calm workspace.</p></article><article class="panel feature-card"><div class="metric-icon">${icon('spark')}</div><div class="panel-kicker">02 / SIMULATE</div><h2 class="panel-title">Compare the next move.</h2><p>Turn a change description into risk-aware implementation scenarios with useful assumptions.</p></article><article class="panel feature-card"><div class="metric-icon">${icon('flask')}</div><div class="panel-kicker">03 / VERIFY</div><h2 class="panel-title">Trace every decision.</h2><p>Connect requirements, test cases, sandbox runs, findings, and applied fixes.</p></article></section>`; }

function renderAuth(mode) { const signup = mode === 'signup'; return `<main class="auth-layout"><section class="auth-visual"><a class="brand" href="/"><img src="/oracle.svg" alt=""/><span>PROJECT ORACLE<small>MISSION CONTROL FOR CODE</small></span></a><div>${scene()}<div class="eyebrow" style="margin-top:24px">${esc(t('mission'))}</div><p class="page-subtitle">${esc(t('heroBody'))}</p></div><small class="muted">API endpoint · ${esc(safeApiBase)}</small></section><section class="auth-form-wrap"><form class="auth-form panel panel-pad" data-form="auth"><div class="eyebrow">${signup ? 'NEW OPERATOR / 01' : 'OPERATOR ACCESS / 01'}</div><h1>${esc(signup ? t('signUp') : t('signIn'))}</h1><p class="page-subtitle">${signup ? 'Create a private workspace for your codebase.' : 'Resume your analysis workspace.'}</p><div class="field"><label for="email">Email</label><input class="input" id="email" name="email" type="email" autocomplete="email" required /></div>${signup ? `<div class="field"><label for="username">Username</label><input class="input" id="username" name="username" minlength="3" required /></div>` : ''}<div class="field"><label for="password">Password</label><input class="input" id="password" name="password" type="password" minlength="${signup?10:1}" maxlength="128" autocomplete="${signup?'new-password':'current-password'}" required />${signup?'<small class="tiny muted">Use at least 10 characters.</small>':''}</div>${signup ? `<div class="field"><label for="full_name">Full name <span class="muted">(optional)</span></label><input class="input" id="full_name" name="full_name" /></div>` : ''}<div id="form-error"></div><button class="btn btn-primary" type="submit">${icon('arrow')}${esc(signup ? t('signUp') : t('signIn'))}</button><p class="tiny muted" style="margin-top:18px">${signup ? `Already have an account? <a href="/login" style="color:var(--cyan)">${esc(t('signIn'))}</a>` : `Need an account? <a href="/signup" style="color:var(--cyan)">${esc(t('signUp'))}</a>`}</p></form></section></main>`; }

const navItems = [['','dashboard','dashboard','grid'],['analysis','analysis','analysis','scan'],['improvements','improvements','improvements','spark'],['graph','graph','graph','graph'],['scenarios','scenarios','scenarios','orbit'],['tests','tests','tests','flask'],['requirements','requirements','requirements','list'],['charts','charts','charts','grid'],['history','history','history','list'],['settings','settings','settings','settings']];
function renderShell(content, active='') { 
  const p = selectedProject(); 
  return `<div class="app-shell">
    <div class="site-header" id="site-header">
      <header class="topbar">
        <a class="brand" href="/app">
          <img src="/oracle.svg" alt=""/>
          <span>PROJECT ORACLE<small>MISSION CONTROL / 01</small></span>
        </a>
        <div class="top-actions">
          <select class="select-project" data-project aria-label="Project">
            ${state.projects.length ? state.projects.map((x) => `<option value="${x.id}" ${p?.id===x.id?'selected':''}>${esc(x.name)}</option>`).join('') : `<option>${esc(t('noProject'))}</option>`}
          </select>
          <select class="select-small" data-lang aria-label="${esc(t('language'))}">
            ${Object.entries(LANGS).map(([k,v]) => `<option value="${k}" ${state.lang===k?'selected':''}>${v}</option>`).join('')}
          </select>
          <span class="user-chip">${esc(state.user?.username || '')}</span>
          <button class="icon-btn" data-action="signout" aria-label="${esc(t('signout'))}">${icon('arrow')}</button>
        </div>
      </header>
      <div class="top-nav-dock">
        <nav class="top-nav-list" role="navigation" aria-label="${esc(t('menu'))}">
          ${navItems.map(([route,key,label,ico]) => `<a href="${appPath(route)}" class="top-nav-link ${active===route?'active':''}">${icon(ico,'nav-icon')}<span>${esc(t(label))}</span></a>`).join('')}
        </nav>
        <div class="top-nav-extra">
          ${state.refreshing ? `<span class="sync-pill" aria-live="polite">Updating…</span>` : ''}
          <a class="top-nav-link ${active==='projects'?'active':''}" href="${appPath('projects')}">${icon('plus','nav-icon')}<span>${esc(t('projects'))}</span></a>
          <div class="top-status-badge">
            <span class="status-dot"></span>
            <span>${esc(state.ai?.active || t('live'))}</span>
          </div>
        </div>
      </div>
    </div>
    <div class="workspace">
      <main class="content">
        ${state.error&&active!=='projects'?`${errorView(state.error)}<div style="height:14px"></div>`:''}
        ${content}
      </main>
    </div>
  </div>`; 
}
function noProjectPage() { return `<div class="page-head"><div><div class="eyebrow">ORBITAL WORKSPACE</div><h1 class="page-title">${esc(t('noProject'))}</h1><p class="page-subtitle">Create a project, upload a ZIP, or import a public Git repository to begin.</p></div></div>${emptyView(t('noProject'), 'Your analysis data will appear here once a project is connected.', `<a class="btn btn-primary" href="${appPath('projects')}">${icon('plus')}${esc(t('createProject'))}</a>`)}`; }
function statsCard(label, value, symbol, tone='') { return `<article class="panel stat-card"><div class="metric-row"><div class="metric-icon ${tone}">${icon(symbol)}</div><span class="metric-label">${esc(label)}</span></div><div class="metric">${esc(value)}</div><div class="metric-label">${esc(label)}</div></article>`; }
function _projectSourceInfo(p) {
  const st = p?.source_status || (p?.has_repository ? (p.repository_type === 'git' ? 'github_connected' : 'zip_uploaded') : (p?.repository_type ? 'source_missing' : 'empty'));
  if (st === 'github_connected') return { hasRepo: true, badgeCls: 'success', label: '✓ GitHub Connected', detail: p.repository_url || 'GitHub repository' };
  if (st === 'git_connected') return { hasRepo: true, badgeCls: 'success', label: '✓ Git Connected', detail: p.repository_url || 'Git repository' };
  if (st === 'zip_uploaded') return { hasRepo: true, badgeCls: 'success', label: '✓ ZIP Uploaded', detail: 'Uploaded ZIP archive' };
  if (st === 'source_missing') return { hasRepo: false, badgeCls: 'critical', label: '⚠ Source Missing', detail: 'Repository files are missing on disk. Connect GitHub or upload a ZIP.' };
  return { hasRepo: false, badgeCls: 'medium', label: '○ Empty Project', detail: 'No source files connected yet.' };
}
function _syncBadge(p) {
  if (!p || p.repository_type !== 'git') return '';
  if (p.sync_status === 'syncing') return `<span class="badge info">Syncing…</span>`;
  if (p.sync_status === 'error') return `<span class="badge critical">Sync Error</span>`;
  if (p.reanalysis_required) return `<span class="badge high">Update Synced · Re-analysis Needed</span>`;
  if (p.sync_status === 'synced') return `<span class="badge success">✓ Synced</span>`;
  return `<span class="badge neutral">${esc(p.sync_status || 'idle')}</span>`;
}
function _formatBytes(bytes) {
  const n = Number(bytes || 0);
  if (!n) return '0 B';
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${(n / 1024).toFixed(1)} KB`;
  return `${(n / (1024 * 1024)).toFixed(2)} MB`;
}
function _renderDoughnutChart(entries, colorMap, emptyMsg) {
  const valid = (entries || []).filter(([, v]) => Number(v || 0) > 0);
  const total = valid.reduce((a, [, v]) => a + Number(v), 0);
  if (!total) return emptyView(emptyMsg || 'No data yet', '');
  const palette = ['#6de5ed', '#a88bff', '#f4bc71', '#ff8492', '#6ee7b7', '#6b92ff', '#f472b6'];
  const r = 48, cx = 64, cy = 64, circ = 2 * Math.PI * r;
  let offset = 0;
  const segs = valid.map(([label, val], idx) => {
    const frac = Number(val) / total;
    const len = frac * circ;
    const col = colorMap[label] || palette[idx % palette.length];
    const seg = `<circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="${col}" stroke-width="18" stroke-dasharray="${len.toFixed(2)} ${circ.toFixed(2)}" stroke-dashoffset="${(-offset).toFixed(2)}" transform="rotate(-90 ${cx} ${cy})"><title>${esc(label)}: ${val} (${Math.round(frac * 100)}%)</title></circle>`;
    offset += len;
    return seg;
  }).join('');
  const legend = valid.slice(0, 7).map(([label, val], idx) => {
    const col = colorMap[label] || palette[idx % palette.length];
    const pct = Math.round((Number(val) / total) * 100);
    return `<div class="score" style="padding:4px 0"><span style="display:inline-flex;align-items:center;gap:6px"><i style="width:9px;height:9px;border-radius:50%;background:${col};display:inline-block"></i>${esc(label)}</span><strong>${val} <span class="tiny muted">(${pct}%)</span></strong></div>`;
  }).join('');
  return `<div style="display:flex;align-items:center;gap:18px;flex-wrap:wrap">
    <svg width="128" height="128" viewBox="0 0 128 128" role="img" aria-label="Doughnut chart">
      <circle cx="${cx}" cy="${cy}" r="${r}" fill="none" stroke="rgba(38,52,75,0.45)" stroke-width="18"/>
      ${segs}
      <text x="${cx}" y="${cy + 4}" text-anchor="middle" fill="#edf4ff" font-size="16" font-weight="700" font-family="DM Mono">${total}</text>
    </svg>
    <div style="flex:1;min-width:150px">${legend}</div>
  </div>`;
}
function _renderDashBars(entries, color, emptyMsg) {
  const valid = (entries || []).filter(([, v]) => Number(v || 0) > 0).slice(0, 8);
  if (!valid.length) return emptyView(emptyMsg || 'No data yet', '');
  const max = Math.max(1, ...valid.map(([, v]) => Number(v || 0)));
  const rowH = 26, w = 360, barStart = 112, barMaxW = 195;
  const h = Math.max(52, valid.length * rowH + 8);
  const rows = valid.map(([label, val], i) => {
    const y = 6 + i * rowH;
    const bw = Math.max(4, (Number(val) / max) * barMaxW);
    const short = String(label).length > 14 ? String(label).slice(0, 13) + '…' : String(label);
    return `<g><title>${esc(label)}: ${val}</title>
      <text x="2" y="${y + 13}" fill="#cbd5e1" font-size="10.5" font-family="DM Mono">${esc(short)}</text>
      <rect x="${barStart}" y="${y + 3}" width="${barMaxW}" height="12" rx="6" fill="rgba(38,52,75,0.5)"/>
      <rect x="${barStart}" y="${y + 3}" width="${bw}" height="12" rx="6" fill="${color}"/>
      <text x="${barStart + barMaxW + 8}" y="${y + 13}" fill="#edf4ff" font-size="11" font-family="DM Mono" font-weight="700">${val}</text>
    </g>`;
  }).join('');
  return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto" role="img" aria-label="Bar chart">${rows}</svg>`;
}
function _renderHealthTrend(history) {
  const pts = (history || []).filter(h => h.health_score != null);
  if (!pts.length) return emptyView('No health history yet', 'Complete an analysis to record your code quality score.');
  if (pts.length === 1) {
    const s = pts[0].health_score;
    return `<div style="padding:8px 4px">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
        <span class="badge info">Scan #${esc(pts[0].id || 1)} Baseline</span>
        <strong style="font-size:1.1rem;color:#6ee7b7">${s} / 100</strong>
      </div>
      <div style="height:10px;border-radius:999px;background:rgba(38,52,75,0.55);overflow:hidden;margin-bottom:10px">
        <div style="width:${Math.max(2, Math.min(100, s))}%;height:100%;background:linear-gradient(90deg,#6de5ed,#6ee7b7)"></div>
      </div>
      <p class="tiny muted">Run a second analysis to plot the health trajectory over time.</p>
    </div>`;
  }
  const w = 520, h = 175, padL = 36, padR = 16, padT = 18, padB = 28;
  const plotW = w - padL - padR, plotH = h - padT - padB;
  const xPos = (i) => padL + (i / (pts.length - 1)) * plotW;
  const yPos = (val) => padT + plotH - (Math.max(0, Math.min(100, val)) / 100) * plotH;
  const poly = pts.map((p, i) => `${xPos(i).toFixed(1)},${yPos(p.health_score).toFixed(1)}`).join(' ');
  const dots = pts.map((p, i) => `<circle cx="${xPos(i).toFixed(1)}" cy="${yPos(p.health_score).toFixed(1)}" r="4" fill="#6ee7b7"><title>Scan #${esc(p.id)}: ${p.health_score}/100</title></circle>`).join('');
  return `<svg class="chart-svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="Health history line chart">
    <line x1="${padL}" y1="${yPos(100)}" x2="${w - padR}" y2="${yPos(100)}" stroke="rgba(160,190,235,0.12)" stroke-dasharray="3 3"/>
    <line x1="${padL}" y1="${yPos(50)}" x2="${w - padR}" y2="${yPos(50)}" stroke="rgba(160,190,235,0.12)" stroke-dasharray="3 3"/>
    <line x1="${padL}" y1="${yPos(0)}" x2="${w - padR}" y2="${yPos(0)}" stroke="rgba(160,190,235,0.12)" stroke-dasharray="3 3"/>
    <text x="${padL - 6}" y="${yPos(100) + 4}" text-anchor="end" fill="#8b9ab2" font-size="10">100</text>
    <text x="${padL - 6}" y="${yPos(50) + 4}" text-anchor="end" fill="#8b9ab2" font-size="10">50</text>
    <text x="${padL - 6}" y="${yPos(0) + 4}" text-anchor="end" fill="#8b9ab2" font-size="10">0</text>
    <polyline fill="none" stroke="#6ee7b7" stroke-width="2.5" points="${poly}"/>
    ${dots}
  </svg>`;
}
function renderDashboard() { 
  const d = state.dashboard; 
  const la = d?.latest_analysis; 
  const attempt = d?.latest_analysis_attempt;
  if (!d) {
    if (state.loading) return loadingView();
    if (state.error && state.projectId) {
      return `<section class="panel panel-pad"><div class="eyebrow">${esc(t('dashboard'))}</div><h1 class="page-title">${esc(t('missionOverview'))}</h1><div class="alert" style="margin-top:16px">${esc(state.error)}</div><div class="toolbar" style="margin-top:16px"><button class="btn btn-primary" data-action="refresh-dashboard">${esc(t('retry'))}</button></div></section>`;
    }
    return noProjectPage();
  }
  const m = la?.metrics || {}; 
  const sm = d.source_metadata || null;
  const findings = la?.top_findings || []; 
  const src = _projectSourceInfo(d.project);
  const isAnalyzing = attempt?.status === 'pending' || attempt?.status === 'running' || d.project?.lifecycle_status === 'analyzing';
  const analysisFailed = !isAnalyzing && (attempt?.status === 'failed' || d.project?.lifecycle_status === 'analysis_failed');
  const sevMap = m.findings_by_severity || {};
  const catMap = m.findings_by_category || {};
  const totalFindings = la ? Object.values(sevMap).reduce((a,b)=>a+b,0) : null;
  const problemDisplay = la ? totalFindings : '—';
  const filesDisplay = sm ? sm.discovered_files : (la ? (m.files_analyzed ?? '—') : '—');
  const totalLinesVal = sm?.total_lines ?? m.total_lines;
  const linesDisplay = totalLinesVal != null ? totalLinesVal.toLocaleString() : '—';
  const healthVal = d.health_score != null ? `${d.health_score}` : (isAnalyzing ? 'RUNNING' : analysisFailed ? 'FAILED' : (src.hasRepo ? 'INDEXED' : 'EMPTY'));
  const langEntries = Object.entries(sm?.languages || {});
  const extEntries = Object.entries(sm?.extensions || {});
  const sevEntries = ['critical', 'high', 'medium', 'low', 'info'].map(k => [k, sevMap[k] || 0]);
  const catEntries = Object.entries(catMap);
  const isGitHub = d.project?.repository_type === 'git';
  const sourceMeta = isGitHub && d.project?.repository_url
    ? `${d.project.repo_owner && d.project.repo_name ? `${d.project.repo_owner}/${d.project.repo_name}` : d.project.repository_url}${d.project.branch ? ` (${d.project.branch})` : ''}${d.project.commit ? ` · ${d.project.commit.slice(0, 7)}` : ''}`
    : '';
  return `<div class="page-head">
    <div>
      <div class="eyebrow">${esc(t('dashboard'))} / ${esc(d.project.name)}</div>
      <h1 class="page-title">${esc(t('missionOverview'))}</h1>
      <div class="toolbar" style="margin-top:8px">
        <span class="badge ${src.badgeCls}">${esc(src.label)}</span>
        ${isGitHub ? _syncBadge(d.project) : ''}
        ${sourceMeta ? `<span class="tiny mono muted">${esc(sourceMeta)}</span>` : ''}
        <span class="tiny muted">${la ? esc(la.summary || 'Latest analysis signal is ready.') : (isAnalyzing ? 'Analyzing repository in background…' : (src.hasRepo ? `Indexed ${sm?.discovered_files ?? 0} files (${sm?.supported_files ?? 0} supported)` : esc(t('noAnalysis'))))}</span>
      </div>
    </div>
    <div class="toolbar">
      ${isGitHub ? `<button class="btn btn-secondary" data-action="sync-project" data-id="${d.project.id}">${icon('refresh')} Sync Now</button>` : ''}
      <button class="btn btn-primary" data-action="run-analysis" ${!src.hasRepo || isAnalyzing ? 'disabled' : ''}>${icon('scan')}${isAnalyzing ? 'Analyzing…' : esc(t('runAnalysis'))}</button>
      <a class="btn btn-secondary" href="${appPath('projects')}">${icon('grid')}${esc(t('projects'))}</a>
    </div>
  </div>
  ${!src.hasRepo ? `<div class="alert info" style="margin-bottom:16px">${esc(t('noRepo'))} <a href="${appPath('projects')}" style="color:var(--cyan);margin-inline-start:8px">${esc(t('projects'))}</a></div>` : ''}
  ${src.hasRepo && isAnalyzing ? `<div class="alert info" style="margin-bottom:16px">${loadingView('Automatic static analysis is running on ' + (sm?.supported_files ?? '') + ' supported files… Results and charts will appear automatically.')}</div>` : ''}
  ${src.hasRepo && analysisFailed ? `<div class="alert" style="margin-bottom:16px">${esc(attempt?.error_message || d.project?.lifecycle_error || 'Analysis failed.')} <button class="btn btn-ghost btn-small" data-action="run-analysis" style="margin-inline-start:8px">${esc(t('retry'))}</button></div>` : ''}
  ${src.hasRepo && !isAnalyzing && !analysisFailed && (sm?.supported_files === 0) ? `<div class="alert info" style="margin-bottom:16px">Discovered ${sm?.discovered_files ?? 0} files, but none are in currently supported static-analysis languages (Python, JS, TS, Java).</div>` : ''}
  ${d.project?.reanalysis_required && !isAnalyzing ? `<div class="alert info" style="margin-bottom:16px">New GitHub commit synced (<code>${esc((d.project.commit || '').slice(0, 7))}</code>). Re-run analysis to update findings and metrics for the latest source. <button class="btn btn-primary btn-small" data-action="run-analysis" style="margin-inline-start:8px">${esc(t('runAnalysis'))}</button></div>` : ''}
  ${d.project?.sync_error ? `<div class="alert" style="margin-bottom:16px">GitHub Sync Notice: ${esc(d.project.sync_error)}</div>` : ''}
  <div class="grid grid-4" style="margin-bottom:16px">
    ${statsCard('Discovered files', filesDisplay, 'grid')}
    ${statsCard(t('lines'), linesDisplay, 'list')}
    ${statsCard(t('problems'), problemDisplay, 'scan')}
    ${statsCard(t('health'), d.health_score != null ? `${d.health_score} / 100` : healthVal, 'spark')}
  </div>
  ${sm ? `<section class="panel panel-pad" style="margin-bottom:16px">
    <div class="section-row">
      <div>
        <div class="panel-kicker">REPOSITORY STATISTICS &amp; LINE METRICS</div>
        <h2 class="panel-title">Codebase Snapshot</h2>
      </div>
      <span class="badge neutral">${esc(d.project.lifecycle_status || 'ready_for_analysis')}</span>
    </div>
    <div class="toolbar" style="gap:16px;margin-top:8px;flex-wrap:wrap">
      <span class="tiny muted">Discovered: <strong>${sm.discovered_files ?? 0}</strong></span>
      <span class="tiny muted">Supported: <strong>${sm.supported_files ?? 0}</strong></span>
      <span class="tiny muted">Unsupported: <strong>${sm.unsupported_files ?? 0}</strong></span>
      <span class="tiny muted">Total Lines: <strong>${(sm.total_lines ?? 0).toLocaleString()}</strong></span>
      <span class="tiny muted">Code: <strong>${(sm.code_lines ?? 0).toLocaleString()}</strong></span>
      <span class="tiny muted">Comments: <strong>${(sm.comment_lines ?? 0).toLocaleString()}</strong></span>
      <span class="tiny muted">Blank: <strong>${(sm.blank_lines ?? 0).toLocaleString()}</strong></span>
      <span class="tiny muted">Size: <strong>${_formatBytes(sm.total_bytes)}</strong></span>
      ${isGitHub && d.project.last_synced_at ? `<span class="tiny muted">Last Synced: <strong>${fmtDate(d.project.last_synced_at)}</strong></span>` : ''}
      ${la?.completed_at ? `<span class="tiny muted">Analyzed: <strong>${fmtDate(la.completed_at)}</strong></span>` : ''}
    </div>
  </section>` : ''}
  <div class="grid grid-2" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row"><div><div class="panel-kicker">SEVERITY BREAKDOWN</div><h2 class="panel-title">Issues by Severity</h2></div><a class="btn btn-ghost btn-small" href="${appPath('analysis')}">${esc(t('details'))}${icon('arrow')}</a></div>
      ${la ? _renderDoughnutChart(sevEntries, { critical: '#ff8492', high: '#f4bc71', medium: '#a88bff', low: '#6de5ed', info: '#8b9ab2' }, 'Zero findings detected') : (isAnalyzing ? loadingView('Computing severity breakdown…') : emptyView(t('noAnalysis')))}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><div><div class="panel-kicker">CATEGORY BREAKDOWN</div><h2 class="panel-title">Issues Distribution</h2></div><a class="btn btn-ghost btn-small" href="${appPath('charts')}">${esc(t('charts'))}${icon('arrow')}</a></div>
      ${la ? _renderDashBars(catEntries, '#6de5ed', 'Zero issue categories') : (isAnalyzing ? loadingView('Computing issue distribution…') : emptyView(t('noAnalysis')))}
    </section>
  </div>
  <div class="grid grid-2" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row"><div><div class="panel-kicker">LANGUAGE COVERAGE</div><h2 class="panel-title">Programming Languages</h2></div></div>
      ${_renderDoughnutChart(langEntries, { python: '#6de5ed', typescript: '#a88bff', javascript: '#f4bc71', java: '#ff8492' }, 'No supported languages detected')}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><div><div class="panel-kicker">REPOSITORY COMPOSITION</div><h2 class="panel-title">Files by Extension</h2></div></div>
      ${_renderDashBars(extEntries, '#a88bff', 'No file extensions indexed')}
    </section>
  </div>
  <div class="grid grid-2" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row"><div><div class="panel-kicker">${esc(t('telemetry'))}</div><h2 class="panel-title">${esc(t('trajectory'))}</h2></div><a class="btn btn-ghost btn-small" href="${appPath('charts')}">${esc(t('charts'))}${icon('arrow')}</a></div>
      ${renderTrend(d.analysis_history || [])}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><div><div class="panel-kicker">QUALITY TREND</div><h2 class="panel-title">Code Quality / Health History</h2></div></div>
      ${_renderHealthTrend(d.analysis_history || [])}
    </section>
  </div>
  <div class="grid grid-2">
    <section class="panel panel-pad">
      <div class="section-row">
        <div>
          <div class="panel-kicker">${esc(t('telemetry'))}</div>
          <h2 class="panel-title">${esc(t('priorityFindings'))}</h2>
        </div>
        <a class="btn btn-ghost btn-small" href="${appPath('analysis')}">${esc(t('details'))}${icon('arrow')}</a>
      </div>
      ${findings.length ? findings.slice(0,5).map((f) => `<div class="finding"><div class="finding-top">${severityBadge(f.severity)}<div><div class="finding-title">${esc(f.title)}</div><div class="finding-meta"><span>${esc(f.file_path)}</span><span>${state.lang==='ar'?'السطر':'line'} ${esc(f.line_start || '—')}</span></div></div></div></div>`).join('') : (la && totalFindings === 0 ? emptyView('Zero findings detected', 'Static analysis completed with no rule findings in supported files.') : (isAnalyzing ? loadingView('Scanning repository files…') : emptyView(t('noAnalysis'))))}
    </section>
    <section class="panel panel-pad">
      <div class="section-row">
        <h2 class="panel-title">${esc(t('requirementsTrace'))} &amp; ${esc(t('recentRuns'))}</h2>
        <a class="btn btn-ghost btn-small" href="${appPath('tests')}">${esc(t('tests'))}</a>
      </div>
      <div class="grid grid-2" style="gap:10px;margin-bottom:12px">
        <div class="score"><span>${esc(t('requirements'))}</span><strong>${d.requirements?.count ?? 0}</strong></div>
        <div class="score"><span>${esc(t('scenarios'))}</span><strong>${d.scenario_count ?? 0}</strong></div>
        <div class="score"><span>${esc(t('improvements'))}</span><strong>${d.improvements?.total ?? 0}</strong></div>
        <div class="score"><span>Test Plans</span><strong>${d.test_plans?.count ?? 0} (${d.test_plans?.cases_count ?? 0} cases)</strong></div>
      </div>
      ${d.test_runs?.length ? d.test_runs.slice(0,3).map((r) => `<div class="score"><span>${esc(r.framework)} · ${fmtDate(r.at)}</span>${severityBadge(r.status)}</div>`).join('') : `<p class="tiny muted">${esc(t('empty'))}</p>`}
    </section>
  </div>`; 
}
function renderTrend(history) { 
  if (!history?.length) return emptyView('No trajectory yet','Run an analysis to record the first baseline.'); 
  const keys = [
    ['critical', '#ff8492'],
    ['high', '#f4bc71'],
    ['medium', '#a88bff'],
    ['low', '#6de5ed'],
  ];
  const max = Math.max(1, ...history.flatMap((x) => keys.map(([k]) => x[k] || 0))); 
  const w = 560, h = 220, padL = 36, padR = 20, padT = 26, padB = 34;
  const plotW = w - padL - padR, plotH = h - padT - padB;
  
  if (history.length === 1) {
    const item = history[0];
    const total = (item.critical||0) + (item.high||0) + (item.medium||0) + (item.low||0);
    return `<div style="padding:8px 4px">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
        <span class="badge info">Scan #${esc(item.id || 1)} Baseline</span>
        <span class="tiny muted">${total} total findings</span>
      </div>
      <div class="grid grid-4" style="gap:8px;margin-bottom:10px">
        <div class="score"><span class="badge critical">critical</span><strong>${item.critical||0}</strong></div>
        <div class="score"><span class="badge high">high</span><strong>${item.high||0}</strong></div>
        <div class="score"><span class="badge medium">medium</span><strong>${item.medium||0}</strong></div>
        <div class="score"><span class="badge low">low</span><strong>${item.low||0}</strong></div>
      </div>
      <svg class="chart-svg" viewBox="0 0 ${w} 85" role="img" aria-label="Finding baseline" style="min-height:85px">
        <line x1="20" y1="38" x2="${w-20}" y2="38" stroke="#263750" stroke-dasharray="4 4" />
        <circle cx="${w/2}" cy="38" r="8" fill="#6de5ed"><title>Scan #${esc(item.id || 1)}: ${total} findings</title></circle>
        <text x="${w/2}" y="68" text-anchor="middle" fill="#8b9ab2" font-size="11" font-family="DM Sans">Baseline recorded · Run a second analysis to compare trajectory</text>
      </svg>
    </div>`;
  }

  const xPos = (i) => padL + (i / (history.length - 1)) * plotW;
  const yPos = (val) => padT + plotH - ((val || 0) / max) * plotH;
  const midVal = Math.round(max / 2);

  const gridLines = [
    [0, yPos(0)],
    [midVal, yPos(midVal)],
    [max, yPos(max)],
  ].map(([val, y]) => `
    <line x1="${padL}" y1="${y}" x2="${w-padR}" y2="${y}" stroke="rgba(160,190,235,0.12)" stroke-dasharray="3 3"/>
    <text x="${padL-6}" y="${y+3}" text-anchor="end" fill="#8b9ab2" font-size="10" font-family="DM Mono">${val}</text>
  `).join('');

  const xLabels = history.map((x, i) => `
    <text x="${xPos(i)}" y="${h-10}" text-anchor="middle" fill="#8b9ab2" font-size="10" font-family="DM Mono">#${esc(x.id || i + 1)}</text>
  `).join('');

  const seriesSvg = keys.map(([key, color]) => {
    const pts = history.map((x, i) => `${xPos(i)},${yPos(x[key])}`).join(' ');
    const dots = history.map((x, i) => `<circle cx="${xPos(i)}" cy="${yPos(x[key])}" r="3.5" fill="${color}" stroke="#0b1322" stroke-width="1"><title>Scan #${esc(x.id || i + 1)} · ${key}: ${x[key] || 0}</title></circle>`).join('');
    return `<polyline points="${pts}" fill="none" stroke="${color}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>${dots}`;
  }).join('');

  const legend = keys.map(([k, c]) => `<span style="display:inline-flex;align-items:center;gap:4px;font-size:10px;color:#cbd5e1"><i style="width:8px;height:8px;border-radius:50%;background:${c};display:inline-block"></i>${k}</span>`).join('');

  return `<div>
    <svg class="chart-svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="Findings over time across ${history.length} scans">
      ${gridLines}
      <line x1="${padL}" y1="${padT}" x2="${padL}" y2="${padT+plotH}" stroke="#263750"/>
      <line x1="${padL}" y1="${padT+plotH}" x2="${w-padR}" y2="${padT+plotH}" stroke="#263750"/>
      ${seriesSvg}
      ${xLabels}
    </svg>
    <div style="display:flex;gap:14px;flex-wrap:wrap;justify-content:center;margin-top:6px">${legend}</div>
  </div>`;
}

function renderProjects() { 
  return `<div class="page-head">
    <div>
      <div class="eyebrow">ORBITAL WORKSPACE / SOURCES</div>
      <h1 class="page-title">${esc(t('projects'))}</h1>
      <p class="page-subtitle">${state.lang==='ar'?'اربط مستودع GitHub أو ارفع ملف ZIP واختر المشروع للتحليل.':'Import a GitHub repository, upload a ZIP archive, or manage your existing projects.'}</p>
    </div>
    <div class="toolbar">
      <button class="btn btn-primary" data-action="new-project">${icon('plus')}${esc(t('createProject'))}</button>
    </div>
  </div>
  ${state.error ? errorView() : ''}
  <div class="grid grid-2">
    ${state.projects.map((p) => {
      const src = _projectSourceInfo(p);
      const isSelected = state.projectId === p.id;
      return `<article class="panel panel-pad">
        <div class="section-row">
          <div class="toolbar" style="gap:6px">
            <span class="badge ${src.badgeCls}">${esc(src.label)}</span>
            ${p.repository_type === 'git' ? _syncBadge(p) : ''}
            ${isSelected ? `<span class="badge info">● Selected</span>` : ''}
          </div>
          <button class="icon-btn" data-action="delete-project" data-id="${p.id}" aria-label="${esc(t('delete'))}">${icon('trash')}</button>
        </div>
        <h2 class="panel-title" style="margin-top:10px">${esc(p.name)}</h2>
        <p class="tiny muted">${esc(p.description || (state.lang==='ar'?'بدون وصف':'No description'))}</p>
        <div class="finding-meta">
          <span>${esc(src.detail)}</span>
          ${p.source_metadata ? `<span>${p.source_metadata.discovered_files ?? 0} files (${p.source_metadata.supported_files ?? 0} supported)</span>` : ''}
          ${p.repository_branch ? `<span>Branch: ${esc(p.repository_branch)}</span>` : ''}
          ${p.repository_commit ? `<span>${esc(p.repository_commit.slice(0,8))}</span>` : ''}
          ${p.last_synced_at ? `<span>Synced ${fmtDate(p.last_synced_at)}</span>` : ''}
          <span>${fmtDate(p.created_at)}</span>
        </div>
        <div class="toolbar" style="margin-top:18px">
          <button class="btn ${isSelected?'btn-primary':'btn-secondary'} btn-small" data-action="select-project" data-id="${p.id}">${isSelected?'● Selected':'Select project'}</button>
          ${src.hasRepo ? `
            ${p.repository_type === 'git' ? `<button class="btn btn-ghost btn-small" data-action="sync-project" data-id="${p.id}">${icon('refresh')} Sync Now</button>` : ''}
            <button class="btn btn-ghost btn-small" data-action="browse-files" data-id="${p.id}">${esc(t('browseFiles'))}</button>
            <button class="btn btn-ghost btn-small" data-action="change-source" data-id="${p.id}">Change Source</button>
            <button class="btn btn-download btn-small" data-action="download-project" data-id="${p.id}" data-name="${esc(p.name)}">${icon('download')} Download ZIP</button>
          ` : `
            <button class="btn btn-ghost btn-small" data-action="connect-git" data-id="${p.id}">${esc(t('importGit'))}</button>
            <label class="btn btn-ghost btn-small">${icon('upload')}${esc(t('upload'))}<input type="file" accept=".zip,application/zip" data-upload="${p.id}" aria-label="${esc(t('upload'))}" hidden /></label>
          `}
        </div>
      </article>`;
    }).join('') || emptyView(t('empty'), 'Create your first project by connecting a GitHub repository, uploading a ZIP, or starting an empty project.')}
  </div>`; 
}
function renderAnalysis() { const job=state.analysis; if (!job) return `<div class="page-head"><div><div class="eyebrow">STATIC SIGNAL / 01</div><h1 class="page-title">${esc(t('analysis'))}</h1><p class="page-subtitle">Run deterministic analysis against the selected repository.</p></div><button class="btn btn-primary" data-action="run-analysis">${icon('scan')}${esc(t('runAnalysis'))}</button></div>${emptyView(t('noAnalysis'), 'The first scan creates the finding map, graph, and coverage data.')}`; const findings=(job.findings||[]).filter((f)=>state.filter==='all'||f.severity===state.filter).filter((f)=>!state.search||`${f.title} ${f.file_path}`.toLowerCase().includes(state.search.toLowerCase())); return `<div class="page-head"><div><div class="eyebrow">STATIC SIGNAL / ${esc(job.status)}</div><h1 class="page-title">${esc(t('analysis'))}</h1><p class="page-subtitle">${esc(job.summary || '')}</p></div><button class="btn btn-primary" data-action="run-analysis">${icon('scan')}${esc(t('runAnalysis'))}</button></div>${job.ai_summary ? `<div class="alert info" style="margin-bottom:16px"><strong>${esc(job.ai_source || 'AI summary')}</strong><br/>${esc(job.ai_summary)}</div>`:''}<div class="panel panel-pad"><div class="section-row"><div class="toolbar"><select class="select-small" data-filter aria-label="${esc(t('filter'))}">${['all','critical','high','medium','low','info'].map((x)=>`<option value="${x}" ${state.filter===x?'selected':''}>${esc(x==='all'?t('all'):x)}</option>`).join('')}</select><input class="input search" data-search placeholder="Search title or file" value="${esc(state.search)}" /></div><span class="pill" id="finding-count">${findings.length} / ${(job.findings||[]).length}</span></div><div id="findings-list">${findings.length ? findings.map((f,i)=>renderFinding(f,job,i)).join('') : emptyView('No findings match this filter')}</div></div>`; }
function renderFinding(f,job,index) { const originalIndex=(job.findings||[]).indexOf(f); return `<article class="finding"><div class="finding-top">${severityBadge(f.severity)}<div style="flex:1"><div class="finding-title">${esc(f.title)}</div><div class="finding-meta"><span>${esc(f.rule_id)}</span><span>${esc(f.file_path)}:${esc(f.line_start||'—')}</span><span>${Math.round((f.confidence||0)*100)}% confidence</span></div></div><button class="btn btn-ghost btn-small" data-action="generate-fix" data-job="${job.id}" data-index="${originalIndex>=0?originalIndex:index}">${icon('spark')}${esc(t('preview'))}</button></div><p class="details">${esc(f.explanation || f.recommendation || '')}</p><details><summary class="tiny muted">${esc(t('details'))}</summary><pre class="code">${esc(f.evidence || f.recommendation || 'No evidence attached.')}</pre></details></article>`; }
function _impStatusBadge(st) {
  const map = {
    new: ['info', '● New'],
    reviewed: ['neutral', '◎ Reviewed'],
    approved: ['success', '✓ Approved'],
    rejected: ['critical', '✗ Rejected'],
    in_progress: ['medium', '◌ In progress'],
    completed: ['success', '✓ Completed'],
  };
  const [cls, label] = map[String(st || '').toLowerCase()] || ['info', esc(st || 'New')];
  return `<span class="badge ${cls}">${label}</span>`;
}
function renderImprovements() {
  const data = state.improvementsData;
  const items = data?.items || [];
  const counts = data?.counts || {};
  const filter = state.improvementsFilter || 'all';
  const visible = filter === 'all' ? items : items.filter((x) => x.status === filter);
  const canGenerate = Boolean(state.analysis?.id);
  const statuses = [
    ['all', `All (${data?.total ?? items.length})`],
    ['new', `New (${counts.new || 0})`],
    ['reviewed', `Reviewed (${counts.reviewed || 0})`],
    ['approved', `Approved (${counts.approved || 0})`],
    ['in_progress', `In progress (${counts.in_progress || 0})`],
    ['completed', `Completed (${counts.completed || 0})`],
    ['rejected', `Rejected (${counts.rejected || 0})`],
  ];
  return `<div class="page-head"><div><div class="eyebrow">PRIORITY ENGINE / AI</div><h1 class="page-title">${esc(t('improvements'))}</h1><p class="page-subtitle">Generate, review, and track persistent improvement suggestions grounded in your project's analysis findings.</p></div><div class="toolbar"><button class="btn btn-ghost btn-small" data-action="refresh-improvements">${esc(t('refresh'))}</button><button class="btn btn-primary" data-action="improvements" ${(!canGenerate || state.improvementsGenerating) ? 'disabled' : ''}>${icon('spark')}${state.improvementsGenerating ? 'Generating…' : (items.length ? 'Generate new batch' : 'Get suggestions')}</button></div></div>
  ${!canGenerate && !items.length ? `<div class="alert info" style="margin-bottom:16px">Run a project analysis first so suggestions can be grounded in real findings.</div>` : ''}
  ${data?.latest_health_score != null || items.length ? `<section class="panel panel-pad" style="margin-bottom:16px">
    <div class="section-row">
      <div><div class="panel-kicker">SAVED SUGGESTIONS</div><h2 class="panel-title" style="margin-top:4px">${items.length} persisted suggestion(s)</h2></div>
      ${data?.latest_health_score != null ? `<span class="badge info">Health score: ${esc(data.latest_health_score)} / 100</span>` : ''}
    </div>
    <div class="tabs" style="margin-bottom:12px">
      ${statuses.map(([k, lbl]) => `<button class="tab ${filter === k ? 'active' : ''}" data-action="filter-improvements" data-status="${k}">${esc(lbl)}</button>`).join('')}
    </div>
    <div id="improvements-result">
      ${visible.length ? visible.map((x) => {
        const busy = state.improvementBusyId === x.id;
        return `<article class="finding">
          <div class="finding-top">
            ${_impStatusBadge(x.status)}
            ${severityBadge(x.priority)}
            <div style="flex:1">
              <div class="finding-title">${esc(x.title)}</div>
              <div class="finding-meta">
                ${x.category ? `<span>Category: ${esc(x.category)}</span>` : ''}
                ${x.linked_file ? `<span>File: ${esc(x.linked_file)}</span>` : ''}
                ${x.linked_rule_id ? `<span>Rule: ${esc(x.linked_rule_id)}</span>` : ''}
                ${x.analysis_id ? `<span>Analysis #${esc(x.analysis_id)}</span>` : ''}
                <span>Source: ${esc(x.source || 'ai')}</span>
                <span>${fmtDate(x.created_at)}</span>
              </div>
            </div>
          </div>
          <p class="details">${esc(x.description)}</p>
          ${x.impact ? `<p class="tiny muted" style="margin:0 0 10px">Impact: ${esc(x.impact)}</p>` : ''}
          <div class="toolbar">
            ${!['completed', 'rejected', 'reviewed'].includes(x.status) ? `<button class="btn btn-ghost btn-small" data-action="imp-status" data-id="${x.id}" data-status="reviewed" ${busy ? 'disabled' : ''}>Mark reviewed</button>` : ''}
            ${!['completed', 'rejected', 'approved'].includes(x.status) ? `<button class="btn btn-ghost btn-small" data-action="imp-status" data-id="${x.id}" data-status="approved" ${busy ? 'disabled' : ''}>${esc(t('approve'))}</button>` : ''}
            ${!['completed', 'rejected', 'in_progress'].includes(x.status) ? `<button class="btn btn-ghost btn-small" data-action="imp-status" data-id="${x.id}" data-status="in_progress" ${busy ? 'disabled' : ''}>In progress</button>` : ''}
            ${!['completed', 'rejected'].includes(x.status) ? `<button class="btn btn-secondary btn-small" data-action="imp-status" data-id="${x.id}" data-status="completed" ${busy ? 'disabled' : ''}>Completed</button>` : ''}
            ${!['completed', 'rejected'].includes(x.status) ? `<button class="btn btn-danger btn-small" data-action="imp-status" data-id="${x.id}" data-status="rejected" ${busy ? 'disabled' : ''}>${esc(t('reject'))}</button>` : ''}
            ${['rejected', 'completed'].includes(x.status) ? `<button class="btn btn-ghost btn-small" data-action="imp-status" data-id="${x.id}" data-status="new" ${busy ? 'disabled' : ''}>Reopen</button>` : ''}
          </div>
        </article>`;
      }).join('') : emptyView('No suggestions in this filter', 'Try selecting All or generate a new batch of suggestions.', '', 'clipboard', 'empty-compact')}
    </div>
  </section>` : `<div id="improvements-result">${emptyView('Ready for a signal', 'Generated suggestions are permanently saved per project and survive navigation, refresh, and sign-out.', '', 'spark', 'empty-compact')}</div>`}`;
}
function renderScenarios() { const batches=Object.groupBy ? Object.groupBy(state.scenarios,s=>s.batch_id) : state.scenarios.reduce((a,s)=>((a[s.batch_id]??=[]).push(s),a),{}); return `<div class="page-head"><div><div class="eyebrow">DECISION LAB / AI</div><h1 class="page-title">${esc(t('scenarios'))}</h1><p class="page-subtitle">Describe a change and compare implementation paths. Scores are estimates.</p></div></div><form class="panel panel-pad" data-form="scenario"><div class="field"><label for="change">Change description</label><textarea class="textarea" id="change" name="change" minlength="10" required placeholder="Add a login rate limit, introduce a cache, or move the persistence layer…"></textarea></div><button class="btn btn-primary" type="submit">${icon('spark')}Suggest approaches</button></form><div id="scenario-list" style="margin-top:16px">${state.scenarios.length ? Object.entries(batches).map(([batch,rows])=>`<section style="margin-bottom:18px"><div class="section-row"><div><div class="panel-kicker">${esc(batch.slice(0,12))} · ${esc(rows[0]?.source||'estimate')}</div><h2 class="panel-title">${esc(rows[0]?.change_description||'Decision')}</h2></div><button class="btn btn-ghost btn-small" data-action="delete-scenario" data-id="${esc(batch)}">${esc(t('delete'))}</button></div><div class="grid grid-3 scenario-grid">${rows.map((s,i)=>renderScenario(s,i)).join('')}</div></section>`).join('') : emptyView('No scenarios generated','Your next design decision will appear here.')}</div>`; }
function renderScenario(s,i) { return `<article class="panel scenario-card"><div class="scenario-num">PATH 0${i+1} · ${esc(s.source || 'estimate')}</div><h2 class="panel-title" style="margin:10px 0">${esc(s.title)}</h2><p class="details">${esc(s.approach)}</p><div class="score"><span>Complexity</span><strong>${score(s.complexity)} / 10</strong></div><div class="score"><span>Risk</span><strong>${score(s.risk)} / 10</strong></div><div class="score"><span>Maintainability</span><strong>${score(s.maintainability)} / 10</strong></div><div class="score"><span>Effort</span><strong>${score(s.effort_hours_low)}–${score(s.effort_hours_high)}h</strong></div><details style="margin-top:13px"><summary class="tiny">Pros, cons & impact</summary><p class="tiny muted">${esc((s.pros||[]).join(' · '))}</p><p class="tiny muted">${esc((s.cons||[]).join(' · '))}</p><p class="tiny muted">${esc(s.performance_impact||'')}</p></details></article>`; }
function renderRequirements() { const trace=new Map(state.traceability.flatMap(r=>(r.tests||[]).map(x=>[x.id,x]))); return `<div class="page-head"><div><div class="eyebrow">TRACEABILITY / REQUIREMENTS</div><h1 class="page-title">${esc(t('requirements'))}</h1><p class="page-subtitle">Capture intent, suggest test cases, review links, and inspect real sandbox execution evidence.</p></div><button class="btn btn-primary" data-action="new-requirement">${icon('plus')}${esc(t('newRequirement'))}</button></div><div class="grid" style="gap:12px">${state.requirements.length ? state.requirements.map((r)=>`<article class="panel panel-pad"><div class="section-row"><div><span class="badge info">${esc(r.key)}</span><h2 class="panel-title" style="margin-top:9px">${esc(r.title)}</h2></div><span class="badge ${esc(r.priority)}">${esc(r.priority)}</span></div><p class="details">${esc(r.description)}</p><div class="section-row"><span class="tiny muted">${r.test_cases?.length||0} test cases · ${(state.traceability.find(x=>x.requirement.id===r.id)?.state||'not_executed').replaceAll('_',' ')}</span><div class="toolbar"><button class="btn btn-ghost btn-small" data-action="add-test" data-id="${r.id}">${icon('plus')}Add test</button><button class="btn btn-secondary btn-small" data-action="suggest-tests" data-id="${r.id}">${icon('spark')}${esc(t('suggest'))}</button></div></div>${r.test_cases?.length ? `<div class="table-wrap"><table><thead><tr><th>Title</th><th>Kind</th><th>Review</th><th>Linked test ID</th><th>Latest execution</th><th></th></tr></thead><tbody>${r.test_cases.map((x)=>{const evidence=trace.get(x.id);return `<tr><td>${esc(x.title)}<br/><small class="muted">${esc(x.expected_result||'')}</small></td><td>${esc(x.kind)}</td><td>${severityBadge(x.status)}</td><td><form class="toolbar" data-form="link-test" data-id="${x.id}"><input class="input" name="linked_test_id" value="${esc(x.linked_test_id||'')}" placeholder="tests/test_x.py::test_name" aria-label="Linked test id" style="min-width:170px;padding:7px"/><button class="btn btn-ghost btn-small">${esc(t('save'))}</button></form></td><td>${severityBadge(evidence?.execution||'not_run')}${evidence?.evidence?`<br/><small class="muted">${esc(evidence.evidence)}</small>`:''}</td><td><div class="toolbar"><button class="btn btn-ghost btn-small" data-action="review-test" data-id="${x.id}" data-status="approved">${esc(t('approve'))}</button><button class="icon-btn" data-action="delete-test-case" data-id="${x.id}" aria-label="${esc(t('delete'))}">${icon('trash')}</button></div></td></tr>`}).join('')}</tbody></table></div>`:''}</article>`).join('') : emptyView(t('empty'), 'Write the intent behind your next change.')}</div>`; }
function _diagBadge(st) {
  const map = {
    ok: ['success', '✓ OK'],
    warn: ['medium', '⚠ Warning'],
    error: ['critical', '✗ Error'],
    running: ['info', '◌ Running'],
    skipped: ['neutral', '– Skipped'],
    pending: ['info', '· Pending'],
  };
  const [cls, label] = map[String(st || '').toLowerCase()] || ['info', esc(st || 'Info')];
  return `<span class="badge ${cls}">${label}</span>`;
}
function _runStatusBadge(st) {
  const map = {
    awaiting_approval: ['medium', '⏳ Awaiting approval'],
    queued: ['info', '◌ Queued'],
    running: ['info', '◌ Running'],
    passed: ['success', '✓ Passed'],
    failed: ['critical', '✗ Failed'],
    blocked: ['critical', '⊘ Blocked'],
    cancelled: ['neutral', '– Cancelled'],
    error: ['critical', '✗ Error'],
    timeout: ['critical', '⏱ Timeout'],
  };
  const [cls, label] = map[String(st || '').toLowerCase()] || ['info', esc(st || 'Unknown')];
  return `<span class="badge ${cls}">${label}</span>`;
}
function _sandboxSummary(p, diag) {
  if (state.diagLoading) {
    return { ready: false, badge: 'running', headline: 'Diagnostics running', detail: 'Checking Docker Engine, sandbox images, and configuration…', frameworkNote: '' };
  }
  const checks = new Map((diag?.checks || []).map((c) => [c.key, c]));
  const sandboxReady = Boolean(p?.sandbox?.available && (diag ? diag.operational : true));
  const hasFrameworks = Boolean(p?.detected?.length);
  if (sandboxReady) {
    return {
      ready: true,
      badge: 'ok',
      headline: 'Ready to run',
      detail: hasFrameworks
        ? 'Docker sandbox is operational and a supported test framework was detected.'
        : 'Docker sandbox is operational, but no supported test files were detected in this repository yet.',
      frameworkNote: hasFrameworks ? '' : 'Framework not detected',
    };
  }
  const cliErr = checks.get('docker_cli')?.status === 'error';
  const engErr = checks.get('docker_engine')?.status === 'error';
  const pyCode = checks.get('python_image')?.code;
  const nodeCode = checks.get('node_image')?.code;
  const cfgCode = checks.get('sandbox_enabled')?.code;
  if (cliErr || engErr) {
    return { ready: false, badge: 'error', headline: 'Docker unavailable', detail: checks.get('docker_engine')?.explanation || checks.get('docker_cli')?.explanation || p?.sandbox?.reason || '', frameworkNote: '' };
  }
  if (cfgCode === 'SANDBOX_DISABLED' && checks.get('python_image')?.status === 'ok') {
    return { ready: false, badge: 'warn', headline: 'Sandbox disabled', detail: checks.get('sandbox_enabled')?.explanation || p?.sandbox?.reason || '', frameworkNote: '' };
  }
  if (pyCode === 'PYTHON_IMAGE_MISSING') {
    return { ready: false, badge: 'error', headline: 'Python image missing', detail: checks.get('python_image')?.explanation || p?.sandbox?.reason || '', frameworkNote: '' };
  }
  if (nodeCode === 'NODE_IMAGE_MISSING_REQUIRED') {
    return { ready: false, badge: 'error', headline: 'Node.js image missing', detail: checks.get('node_image')?.explanation || p?.sandbox?.reason || '', frameworkNote: '' };
  }
  return { ready: false, badge: 'error', headline: 'Repair required', detail: checks.get('overall')?.explanation || p?.sandbox?.reason || 'Sandbox environment requires repair before tests can run.', frameworkNote: '' };
}
function _caseReviewBadge(st) {
  const map = {
    needs_review: ['medium', '◎ Needs review'],
    approved: ['success', '✓ Approved'],
    rejected: ['critical', '✗ Rejected'],
    not_executable: ['neutral', '⊘ Manual only'],
  };
  const [cls, label] = map[String(st || '').toLowerCase()] || ['info', esc(st || 'Review')];
  return `<span class="badge ${cls}">${label}</span>`;
}
function _caseExecBadge(st) {
  const map = {
    not_run: ['info', '· Not run'],
    passed: ['success', '✓ Passed'],
    failed: ['critical', '✗ Failed'],
    skipped: ['neutral', '– Skipped'],
    error: ['critical', '✗ Error'],
    not_executable: ['neutral', '– Not executable'],
  };
  const [cls, label] = map[String(st || '').toLowerCase()] || ['info', esc(st || 'Not run')];
  return `<span class="badge ${cls}">${label}</span>`;
}
function _activeTestPlan() {
  if (!state.testPlans?.length) return null;
  return state.testPlans.find((tp) => tp.id === state.activeTestPlanId) || state.testPlans[0];
}
function renderTests() {
  const p = state.testPlan;
  const diag = state.sandboxDiag;
  const tplan = _activeTestPlan();
  const planCases = tplan?.cases || [];
  const approvedPlanCases = planCases.filter((c) => c.review_status === 'approved' && c.executable);
  const hasApprovedPlan = approvedPlanCases.length > 0 && tplan && tplan.framework !== 'manual';
  const hasFrameworks = Boolean(p?.detected?.length);
  const sandboxReady = Boolean(p?.sandbox?.available && (diag ? diag.operational : true));
  const hasActiveRun = state.testRuns.some((r) => ['queued', 'running'].includes(r.status));
  const ready = Boolean((hasFrameworks || hasApprovedPlan) && sandboxReady && !hasActiveRun && !state.testCreating && !state.diagLoading);
  const isAdmin = Boolean(state.user?.is_superuser);
  const repairRunning = state.repairJob?.status === 'running';
  const showRepair = !diag?.operational || !p?.sandbox?.available || Boolean(state.repairJob);
  const summary = _sandboxSummary(p, diag);
  const disabledReason = state.diagLoading
    ? 'Checking sandbox diagnostics…'
    : !sandboxReady
      ? `Sandbox unavailable: ${summary.headline}`
      : !(hasFrameworks || hasApprovedPlan)
        ? (tplan ? 'Approve at least one executable test case below to run' : 'Generate a test plan first or add repository test files')
        : hasActiveRun
          ? 'A test run is already queued or running'
          : state.testCreating
            ? 'Creating test run…'
            : '';
  const runBtnLabel = hasActiveRun ? 'Running tests…' : state.testCreating ? 'Creating run…' : t('runTests');
  const q = (state.planCaseSearch || '').trim().toLowerCase();
  const f = state.planCaseFilter || 'all';
  const filteredCases = planCases.filter((c) => {
    if (f === 'existing' && c.origin !== 'existing') return false;
    else if (f === 'ai_generated' && c.origin !== 'ai_generated') return false;
    else if (['needs_review', 'approved', 'rejected', 'not_executable'].includes(f) && c.review_status !== f) return false;
    if (q && !(`${c.name} ${c.target_file} ${c.target_symbol || ''} ${c.category} ${c.description}`.toLowerCase().includes(q))) return false;
    return true;
  });
  return `<div class="page-head"><div><div class="eyebrow">VERIFICATION / SANDBOX</div><h1 class="page-title">${esc(t('tests'))}</h1><p class="page-subtitle">Analyze source code, generate and review project-specific tests, then approve execution inside the local Docker sandbox.</p></div><div class="toolbar"><button class="btn btn-secondary" data-action="generate-test-plan" ${state.planGenerating ? 'disabled' : ''}>${icon('spark')}${state.planGenerating ? 'Generating plan…' : (tplan ? 'Regenerate Test Plan' : 'Generate Test Plan')}</button><button class="btn btn-primary" data-action="create-test" ${!ready ? `disabled title="${esc(disabledReason)}" aria-disabled="true"` : ''}>${icon('flask')}${esc(runBtnLabel)}</button>${!ready && disabledReason ? `<span class="tiny muted">${esc(disabledReason)}</span>` : ''}</div></div>
  ${p ? `<div class="grid grid-2" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row" style="margin-bottom:8px">
        <div class="panel-kicker">DETECTED FRAMEWORKS</div>
        ${hasFrameworks ? _diagBadge('ok') : hasApprovedPlan ? `<span class="badge info">Approved Test Plan Ready</span>` : `<span class="badge medium">Framework not detected</span>`}
      </div>
      ${hasFrameworks ? p.detected.map((x) => `<div class="score"><span>${esc(x.label)}<br/><small class="muted">${esc(x.evidence)}</small></span><strong>${esc(x.framework)}</strong></div>`).join('') : (hasApprovedPlan ? `
        <div class="alert info" style="margin-top:8px">
          <strong>No repository test files found — using Approved Intelligent Test Plan #${tplan.id} (${esc(tplan.framework)}).</strong><br/>
          ${approvedPlanCases.length} approved executable test case(s) are ready to run in the local Docker sandbox.
        </div>` : `
        <div class="alert info" style="margin-top:8px">
          <strong>No existing test files detected in this repository.</strong><br/>
          Click <strong>Generate Test Plan</strong> and approve at least one executable test case below, or add real test files matching the patterns below.
        </div>
        <div class="tiny muted" style="margin-top:10px;line-height:1.6">
          <strong>Supported runners &amp; detection patterns:</strong><br/>
          • <strong>Python (pytest):</strong> <code>test_*.py</code>, <code>*_test.py</code>, <code>pytest.ini</code>, or <code>conftest.py</code><br/>
          • <strong>JavaScript (Node.js <code>node:test</code>):</strong> <code>*.test.js</code> or <code>*.test.mjs</code><br/>
          Once a plan is approved or test files are added, click <strong>Run tests</strong> or <strong>Retry Diagnostics</strong>.
        </div>`)}
    </section>
    <section class="panel panel-pad">
      <div class="section-row" style="margin-bottom:8px">
        <div class="panel-kicker">SANDBOX STATUS</div>
        ${_diagBadge(summary.badge)}
      </div>
      <h2 class="panel-title" style="margin:6px 0 10px">${esc(summary.headline)}</h2>
      <p class="details" style="margin:0 0 8px">${esc(summary.detail)}</p>
      ${summary.frameworkNote ? `<p class="tiny" style="color:var(--amber);margin:0 0 10px">Note: The sandbox itself is ready; only test files are missing in the selected project.</p>` : ''}
      <div class="toolbar" style="margin:12px 0 8px">
        <button class="btn btn-ghost btn-small" data-action="retry-diagnostics" ${state.diagLoading ? 'disabled' : ''}>${state.diagLoading ? 'Checking…' : 'Retry Diagnostics'}</button>
        ${showRepair ? `<button class="btn btn-secondary btn-small" data-action="repair-sandbox" ${(!isAdmin || repairRunning) ? 'disabled' : ''}>${repairRunning ? 'Repairing…' : 'Repair Environment'}</button>` : ''}
      </div>
      ${showRepair && !isAdmin ? `<p class="tiny muted">Administrator privileges (superuser) are required to repair the server sandbox environment.</p>` : ''}
      ${diag && !diag.can_repair ? `<div class="alert" style="margin-top:8px">Docker CLI or Docker Engine is not available on the server. Start Docker Desktop on the host, then click Retry Diagnostics.</div>` : ''}
      <p class="tiny muted" style="margin-top:8px">Supported runners: pytest and Node.js built-in node:test. Requirement cases are matched to real test IDs after a run.</p>
    </section>
  </div>` : loadingView()}
  ${diag ? `<section class="panel panel-pad" style="margin-bottom:16px">
    <div class="section-row">
      <div><div class="panel-kicker">ENVIRONMENT DIAGNOSTICS</div><h2 class="panel-title" style="margin-top:4px">Diagnostics details</h2></div>
      ${_diagBadge(diag.operational ? 'ok' : 'error')}
    </div>
    <div class="grid grid-2">
      ${(diag.checks || []).map((c) => {
        const isOptionalNode = c.key === 'node_image' && !diag.node_needed;
        return `<article class="finding" style="border:1px solid var(--line);border-radius:10px">
          <div class="finding-top">${_diagBadge(c.status)}<div style="flex:1"><div class="finding-title">${esc(c.label)} <span class="tiny muted">(${isOptionalNode ? 'Optional' : 'Required'})</span></div><p class="details" style="margin:4px 0 0">${esc(c.explanation)}</p>${isOptionalNode && c.status === 'warn' ? `<p class="tiny muted" style="margin:4px 0 0">Optional: This project does not require Node.js tests, so your Python sandbox remains fully operational.</p>` : ''}${c.recommended_action ? `<p class="tiny muted" style="margin:4px 0 0">Action: ${esc(c.recommended_action)}</p>` : ''}</div></div>
        </article>`;
      }).join('')}
    </div>
  </section>` : ''}
  ${state.repairJob ? `<section class="panel panel-pad" style="margin-bottom:16px">
    <div class="section-row">
      <div><div class="panel-kicker">ENVIRONMENT REPAIR</div><h2 class="panel-title" style="margin-top:4px">Repair progress</h2></div>
      ${_diagBadge(state.repairJob.status === 'completed' ? 'ok' : state.repairJob.status === 'failed' ? 'error' : 'running')}
    </div>
    ${state.repairJob.error ? `<div class="alert" style="margin-bottom:12px">${esc(state.repairJob.error)}</div>` : ''}
    ${state.repairJob.status === 'completed' ? `<div class="alert success" style="margin-bottom:12px">Sandbox environment repaired and verified. You can now run approval-gated tests when a supported framework is present.</div>` : ''}
    <div>
      ${(state.repairJob.steps || []).map((s) => `<div class="score"><span><strong>${esc(s.label)}</strong><br/><small class="muted">${esc(s.detail)}</small></span>${_diagBadge(s.status)}</div>`).join('')}
    </div>
  </section>` : ''}
  <section class="panel panel-pad" style="margin-bottom:16px">
    <div class="section-row">
      <div>
        <div class="panel-kicker">INTELLIGENT TEST PLAN &amp; REVIEW</div>
        <h2 class="panel-title" style="margin-top:4px">${tplan ? `${esc(tplan.title)} · ${planCases.length} test case(s)` : 'Generated test plan'}</h2>
      </div>
      ${tplan ? `<div class="toolbar">
        ${state.testPlans.length > 1 ? `<select class="select-small" data-select-test-plan aria-label="Select test plan">${state.testPlans.map((tp) => `<option value="${tp.id}" ${tp.id === tplan.id ? 'selected' : ''}>#${tp.id} · ${esc(tp.framework)} (${tp.cases?.length || 0})</option>`).join('')}</select>` : ''}
        <button class="btn btn-ghost btn-small" data-action="bulk-plan-decision" data-plan="${tplan.id}" data-status="approved" ${!planCases.some(c => c.executable) ? 'disabled' : ''}>Approve all executable</button>
        <button class="btn btn-danger btn-small" data-action="bulk-plan-decision" data-plan="${tplan.id}" data-status="rejected" ${!planCases.some(c => c.executable) ? 'disabled' : ''}>Reject all</button>
      </div>` : ''}
    </div>
    ${tplan ? `
      <p class="details" style="margin:0 0 10px">${esc(tplan.summary || '')}</p>
      <div class="toolbar" style="margin-bottom:12px">
        <span class="pill">Approved executable: ${approvedPlanCases.length}</span>
        <span class="pill">Languages: ${esc((tplan.source_snapshot?.languages || []).join(', ') || 'none')}</span>
        <span class="pill">Inspected files: ${esc(tplan.source_snapshot?.files_inspected ?? '—')}</span>
      </div>
      <div class="toolbar" style="margin-bottom:12px">
        <input class="input search" data-plan-search placeholder="Search test name, file, symbol…" value="${esc(state.planCaseSearch)}" />
        <select class="select-small" data-plan-filter aria-label="Filter test cases">
          <option value="all" ${f === 'all' ? 'selected' : ''}>All (${planCases.length})</option>
          <option value="needs_review" ${f === 'needs_review' ? 'selected' : ''}>Needs review (${planCases.filter(c => c.review_status === 'needs_review').length})</option>
          <option value="approved" ${f === 'approved' ? 'selected' : ''}>Approved (${planCases.filter(c => c.review_status === 'approved').length})</option>
          <option value="rejected" ${f === 'rejected' ? 'selected' : ''}>Rejected (${planCases.filter(c => c.review_status === 'rejected').length})</option>
          <option value="not_executable" ${f === 'not_executable' ? 'selected' : ''}>Manual / Not executable (${planCases.filter(c => c.review_status === 'not_executable').length})</option>
          <option value="ai_generated" ${f === 'ai_generated' ? 'selected' : ''}>AI-generated (${planCases.filter(c => c.origin === 'ai_generated').length})</option>
          <option value="existing" ${f === 'existing' ? 'selected' : ''}>Existing tests (${planCases.filter(c => c.origin === 'existing').length})</option>
        </select>
      </div>
      ${filteredCases.length ? filteredCases.map((c) => {
        const busy = state.caseBusyId === c.id;
        return `<article class="finding">
          <div class="finding-top">
            ${_caseReviewBadge(c.review_status)}
            ${_caseExecBadge(c.execution_status)}
            <span class="badge ${c.origin === 'existing' ? 'info' : 'neutral'}">${c.origin === 'existing' ? 'Existing' : 'AI-generated'}</span>
            <div style="flex:1">
              <div class="finding-title">${esc(c.name)}</div>
              <div class="finding-meta">
                <span>File: ${esc(c.target_file)}</span>
                ${c.target_symbol ? `<span>Symbol: ${esc(c.target_symbol)}</span>` : ''}
                <span>Category: ${esc(c.category)}</span>
                <span>Priority: ${esc(c.priority)}</span>
              </div>
            </div>
            ${c.executable ? `<div class="toolbar">
              ${c.review_status !== 'approved' ? `<button class="btn btn-ghost btn-small" data-action="case-decision" data-plan="${tplan.id}" data-id="${c.id}" data-status="approved" ${busy ? 'disabled' : ''}>${esc(t('approve'))}</button>` : ''}
              ${c.review_status !== 'rejected' ? `<button class="btn btn-danger btn-small" data-action="case-decision" data-plan="${tplan.id}" data-id="${c.id}" data-status="rejected" ${busy ? 'disabled' : ''}>${esc(t('reject'))}</button>` : ''}
            </div>` : ''}
          </div>
          <p class="details" style="margin:8px 0 4px">${esc(c.description)}</p>
          <p class="tiny muted" style="margin:0 0 6px"><strong>Expected:</strong> ${esc(c.expected_behavior)} · <strong>Why:</strong> ${esc(c.reason)}</p>
          ${c.non_executable_reason ? `<div class="alert info" style="margin:8px 0">${esc(c.non_executable_reason)}</div>` : ''}
          <details style="margin-top:8px">
            <summary class="tiny" style="cursor:pointer">Assumptions &amp; test details</summary>
            <div class="details" style="margin-top:8px">
              ${c.assumptions?.length ? `<ul style="margin:0 0 8px;padding-inline-start:18px">${c.assumptions.map((a) => `<li>${esc(a)}</li>`).join('')}</ul>` : ''}
              ${c.code ? `<pre class="code">${esc(c.code)}</pre>` : ''}
            </div>
          </details>
        </article>`;
      }).join('') : emptyView('No matching test cases', 'Adjust your filter or search query.', '', 'clipboard', 'empty-compact')}
    ` : emptyView('No generated test plan yet', 'Click Generate Test Plan above to analyze source files and build reviewable, project-specific test cases without modifying your repository.', '', 'spark', 'empty-compact')}
  </section>
  <details class="panel panel-pad" style="margin-bottom:16px">
    <summary class="panel-title" style="cursor:pointer">How Test Execution Works (Local Docker Sandbox)</summary>
    <div class="details" style="margin-top:12px">
      <p style="margin:0 0 8px"><strong>Local execution workflow:</strong></p>
      <ol style="margin:0 0 12px;padding-inline-start:18px;line-height:1.7">
        <li>PROJECT ORACLE frontend sends a test-run plan request to its local backend.</li>
        <li>Backend stages an approval-gated run (status: <em>Awaiting approval</em>).</li>
        <li>You explicitly approve the run before any container starts.</li>
        <li>Backend executes the allowlisted runner inside a disposable Docker container on your local Docker Desktop Engine.</li>
        <li>Parsed counts and redacted logs are returned to PROJECT ORACLE.</li>
      </ol>
      <p style="margin:0 0 6px"><strong>Container security boundaries:</strong> Tests run inside Docker (never directly on the Windows host), with networking disabled (<code>--network none</code>), repository files mounted read-only, an unprivileged container user (UID 65534), dropped Linux capabilities (<code>--cap-drop ALL</code>), and CPU, memory, PID, and timeout limits.</p>
      <p class="tiny muted" style="margin:0">Note: This is local execution using your machine's Docker Desktop installation—test code is not sent to a cloud test runner.</p>
    </div>
  </details>
  <section class="panel panel-pad" id="run-history-panel"><div class="section-row"><h2 class="panel-title">Run history</h2><button class="btn btn-ghost btn-small" data-action="load-tests">${esc(t('refresh'))}</button></div>${state.testRuns.length ? state.testRuns.map((r) => {
    const busy = Boolean(state.testActionBusy[r.id]);
    return `<article class="finding"><div class="finding-top">${_runStatusBadge(r.status)}<div style="flex:1"><div class="finding-title">${esc(r.framework)} · ${fmtDate(r.created_at)}</div><div class="finding-meta"><span>${esc(r.command_display)}</span><span>Passed: ${r.tests_passed ?? '—'}</span><span>Failed: ${r.tests_failed ?? '—'}</span><span>Total: ${r.tests_total ?? '—'}</span><span>Exit: ${r.exit_code != null ? esc(r.exit_code) : '—'}</span><span>Duration: ${r.duration_seconds != null ? `${esc(r.duration_seconds)}s` : '—'}</span>${r.runner ? `<span>Runner: ${esc(r.runner)}</span>` : ''}</div></div>${['awaiting_approval', 'queued', 'running'].includes(r.status) ? `<div class="toolbar">${r.status === 'awaiting_approval' ? `<button class="btn btn-ghost btn-small" data-action="approve-test" data-id="${r.id}" ${busy ? 'disabled' : ''}>${busy ? 'Working…' : esc(t('approve'))}</button>` : ''}<button class="btn btn-danger btn-small" data-action="cancel-test" data-id="${r.id}" ${busy ? 'disabled' : ''}>${esc(t('cancel'))}</button></div>` : ''}</div>${r.status === 'awaiting_approval' ? `<div class="alert info" style="margin-top:10px">Approval required: Review the command above and click <strong>Approve</strong> to execute it inside the local Docker sandbox.</div>` : ''}${r.blocked_reason ? `<p class="details">${esc(r.blocked_reason)}</p>` : ''}${r.stdout || r.stderr ? `<details style="margin-top:10px"><summary class="tiny">${esc(t('details'))}</summary><pre class="code">${esc((r.stdout || '') + '\n' + (r.stderr || ''))}</pre></details>` : ''}</article>`;
  }).join('') : emptyView('No test runs for this project yet', 'Run history is specific to the selected project. Once a supported framework is detected and you approve a run, execution results will appear here.', '', 'clipboard', 'empty-compact')}</section>`;
}
function renderGraph() { 
  const nodes=state.graph?.nodes||[];
  const edges=state.graph?.edges||[];
  const filteredNodes = nodes.filter(n => (state.graphFilter==='all' || n.type===state.graphFilter) && (!state.graphSearch || n.id.toLowerCase().includes(state.graphSearch.toLowerCase())));
  return `<div class="page-head">
    <div>
      <div class="eyebrow">ARCHITECTURE / 3D IMPACT TOPOLOGY</div>
      <h1 class="page-title">${esc(t('graph'))}</h1>
      <p class="page-subtitle">${state.lang==='ar'?'استكشف بنية الملفات والاعتماديات ثلاثية الأبعاد وتأثير التغيير المتعدي.':'Interactive 3D architecture topology. Drag to orbit, scroll to zoom, click any node to inspect direct & transitive impact.'}</p>
    </div>
    <div class="toolbar">
      <button class="btn btn-ghost btn-small" data-action="toggle-graph-mode">${state.graphMode==='3d'?'Switch to 2D':'Switch to 3D'}</button>
      <button class="btn btn-secondary" data-action="load-graph">${esc(t('refresh'))}</button>
    </div>
  </div>
  <div class="graph-layout-3d">
    <div class="panel panel-pad">
      <div class="graph-toolbar">
        <div class="toolbar" style="flex:1">
          <input class="input search" id="graph-search" placeholder="${state.lang==='ar'?'ابحث عن ملف أو مكتبة...':'Search file or package…'}" value="${esc(state.graphSearch)}" style="max-width:240px" />
          <select class="select-small" id="graph-filter" aria-label="Node type filter">
            <option value="all" ${state.graphFilter==='all'?'selected':''}>${esc(t('all'))} (${nodes.length})</option>
            <option value="file" ${state.graphFilter==='file'?'selected':''}>Source files (${nodes.filter(n=>n.type==='file').length})</option>
            <option value="external" ${state.graphFilter==='external'?'selected':''}>External pkgs (${nodes.filter(n=>n.type==='external').length})</option>
          </select>
        </div>
        <div class="toolbar">
          <button class="btn btn-ghost btn-small" data-action="graph-zoom-in" title="Zoom in">+</button>
          <button class="btn btn-ghost btn-small" data-action="graph-zoom-out" title="Zoom out">−</button>
          <button class="btn btn-ghost btn-small" data-action="graph-fit">Fit graph</button>
          <button class="btn btn-ghost btn-small" data-action="graph-reset">Reset camera</button>
        </div>
      </div>
      <div class="graph-stage-wrap" id="graph-stage">
        <div class="graph-hud-top">
          <span class="pill" id="graph-engine-badge">${state.graphMode==='3d'?'3D WebGL':'2D Canvas'} · ${filteredNodes.length} nodes · ${edges.length} edges</span>
        </div>
        <div class="graph-tooltip" id="graph-tooltip"></div>
        <div class="graph-hud-legend">
          <span><i class="graph-legend-dot" style="background:#ff6b81"></i>High/Critical risk</span>
          <span><i class="graph-legend-dot" style="background:#f4bc71"></i>Hub (fan-in ≥ 4)</span>
          <span><i class="graph-legend-dot" style="background:#38bdf8"></i>Source file</span>
          <span><i class="graph-legend-dot" style="background:#a88bff"></i>External pkg</span>
        </div>
      </div>
      <div class="field graph-node-picker">
        <label for="graph-node">Choose a dependency node</label>
        <select class="select" id="graph-node" data-graph-node ${filteredNodes.length?'':'disabled'}>
          <option value="">${filteredNodes.length?'Select a file or package…':'No graph nodes available'}</option>
          ${filteredNodes.map(n=>`<option value="${esc(n.id)}" ${state.selectedGraphNode?.id===n.id?'selected':''}>${esc(n.id)} (in:${n.fan_in||0} / out:${n.fan_out||0})</option>`).join('')}
        </select>
      </div>
    </div>
    <aside class="panel graph-detail" id="graph-detail">${state.selectedGraphNode ? loadingView() : emptyView(t('selectNode'),'Click any node in the 3D space or pick one from the dropdown to inspect dependencies & impact.')}</aside>
  </div>`; 
}
function _calcHealthScore(metrics) {
  if (!metrics) return 0;
  const sev = metrics.findings_by_severity || {};
  const penalty = (sev.critical || 0) * 14 + (sev.high || 0) * 7 + (sev.medium || 0) * 3 + (sev.low || 0) * 1;
  return Math.max(5, Math.min(100, Math.round(100 - penalty)));
}

function renderCharts() {
  const d = state.dashboard;
  const la = d?.latest_analysis;
  if (!la) {
    return `<div class="page-head"><div><div class="eyebrow">TELEMETRY / ANALYTICS</div><h1 class="page-title">${esc(t('charts'))}</h1><p class="page-subtitle">Engineering analytics across findings, risk, complexity, dependencies, and verification.</p></div><button class="btn btn-secondary" data-action="refresh-dashboard">${esc(t('refresh'))}</button></div>${emptyView(t('noAnalysis'), 'Run an analysis to populate all 15 engineering analytics charts.')}`;
  }

  const history = d.analysis_history || [];
  const allFindings = state.analysis?.findings || [];
  const filesMap = state.analysis?.coverage?.files || {};
  const langMap = la.coverage?.languages || {};
  const graphNodes = state.graph?.nodes || [];
  const graphEdges = state.graph?.edges || [];
  const scenarios = state.scenarios || [];
  const fixes = state.fixes || [];
  const runs = state.testRuns || [];

  const filtered = allFindings.filter(f =>
    (state.chartSeverity === 'all' || f.severity === state.chartSeverity) &&
    (state.chartCategory === 'all' || f.category === state.chartCategory)
  );
  const categories = [...new Set(allFindings.map(f => f.category).filter(Boolean))];

  // 1. Severity counts (filtered)
  const sevCounts = { critical: 0, high: 0, medium: 0, low: 0, info: 0 };
  filtered.forEach(f => { sevCounts[f.severity] = (sevCounts[f.severity] || 0) + 1; });

  // 3. Category counts
  const catCounts = {};
  filtered.forEach(f => { catCounts[f.category || 'other'] = (catCounts[f.category || 'other'] || 0) + 1; });

  // 4. Findings by programming language
  const langFindings = {};
  filtered.forEach(f => {
    const lang = filesMap[f.file_path]?.language || 'other';
    langFindings[lang] = (langFindings[lang] || 0) + 1;
  });

  // 5. Findings by file (top 8 hotspots)
  const fileCounts = {};
  filtered.forEach(f => { fileCounts[f.file_path] = (fileCounts[f.file_path] || 0) + 1; });
  const topFiles = Object.entries(fileCounts).sort((a, b) => b[1] - a[1]).slice(0, 8);

  // 6 & 7. Risk & Issue Density
  const totalLoc = Math.max(1, la.metrics?.total_lines || 0);
  const density = ((filtered.length / totalLoc) * 1000).toFixed(2);
  const riskWeights = { critical: 10, high: 6, medium: 3, low: 1, info: 0.5 };
  const totalRiskPts = filtered.reduce((s, f) => s + (riskWeights[f.severity] || 1), 0);
  const healthScore = _calcHealthScore(la.metrics);

  // 8. Project Health over time
  const healthSeries = history.map((h, idx) => ({
    label: `#${idx + 1}`,
    val: _calcHealthScore({ findings_by_severity: h }),
    total: h.total_findings ?? ((h.critical||0)+(h.high||0)+(h.medium||0)+(h.low||0)+(h.info||0)),
  }));

  // 9. Complexity distribution (lines & symbols per file)
  const fileEntries = Object.entries(filesMap);
  const compBuckets = { 'Small (<100 LOC)': 0, 'Medium (100-300)': 0, 'Large (300-600)': 0, 'Complex (600+)': 0 };
  fileEntries.forEach(([, info]) => {
    const l = info.lines || 0;
    if (l < 100) compBuckets['Small (<100 LOC)']++;
    else if (l < 300) compBuckets['Medium (100-300)']++;
    else if (l < 600) compBuckets['Large (300-600)']++;
    else compBuckets['Complex (600+)']++;
  });

  // 10. Maintainability indicators
  const parseErrors = Object.values(langMap).reduce((s, x) => s + (x.parse_errors || 0), 0);
  const archCycles = allFindings.filter(f => f.rule_id === 'ARCH-CYCLE').length;
  const highHubs = graphNodes.filter(n => n.type === 'file' && (n.fan_in || 0) >= 4).length;

  // 11 & 12. Scan comparison + New/Fixed/Recurring
  const prevScan = history.length >= 2 ? history[history.length - 2] : null;
  const currScan = history.length >= 1 ? history[history.length - 1] : null;
  let newCount = 0, fixedCount = 0, recurCount = 0;
  if (prevScan && currScan && Array.isArray(prevScan.finding_keys) && Array.isArray(currScan.finding_keys)) {
    const prevSet = new Set(prevScan.finding_keys);
    const currSet = new Set(currScan.finding_keys);
    currSet.forEach(k => { if (prevSet.has(k)) recurCount++; else newCount++; });
    prevSet.forEach(k => { if (!currSet.has(k)) fixedCount++; });
  }

  // 13. Dependency statistics
  const intEdges = graphEdges.filter(e => e.kind === 'internal').length;
  const extEdges = graphEdges.filter(e => e.kind === 'external').length;
  const topHubs = [...graphNodes].filter(n => n.type === 'file').sort((a, b) => (b.fan_in || 0) - (a.fan_in || 0)).slice(0, 5);

  // 15. Fix & Verification stats
  const appliedActive = fixes.filter(f => !f.reverted).length;
  const revertedCount = fixes.filter(f => f.reverted).length;
  const passedRuns = runs.filter(r => r.status === 'passed').length;

  const tabs = [
    ['overview', 'All Telemetry (15)'],
    ['severity', 'Severity & Risk'],
    ['history', 'Trends & Diff'],
  ];

  const renderSvgBars = (entries, color = '#6de5ed', clickableType = null) => {
    if (!entries.length) return `<p class="tiny muted">No data in current filter.</p>`;
    const max = Math.max(1, ...entries.map(([, v]) => Number(v || 0)));
    const rowH = 28, w = 360, barStart = 128, barMaxW = 185;
    const h = Math.max(60, entries.length * rowH + 12);
    const rowsSvg = entries.map(([label, val], i) => {
      const y = 10 + i * rowH;
      const bw = Math.max(3, (Number(val || 0) / max) * barMaxW);
      const short = String(label).length > 17 ? '…' + String(label).slice(-16) : String(label);
      return `<g class="${clickableType ? 'chart-clickable' : ''}" ${clickableType ? `data-chart-nav="${clickableType}" data-val="${esc(label)}" style="cursor:pointer"` : ''}>
        <title>${esc(label)}: ${val}</title>
        <text x="4" y="${y + 13}" fill="#cbd5e1" font-size="10.5" font-family="DM Mono">${esc(short)}</text>
        <rect x="${barStart}" y="${y + 3}" width="${barMaxW}" height="12" rx="6" fill="rgba(38,52,75,0.55)"/>
        <rect x="${barStart}" y="${y + 3}" width="${bw}" height="12" rx="6" fill="${color}"/>
        <text x="${barStart + barMaxW + 8}" y="${y + 13}" fill="#edf4ff" font-size="11" font-family="DM Mono" font-weight="700">${val}</text>
      </g>`;
    }).join('');
    return `<svg viewBox="0 0 ${w} ${h}" style="width:100%;height:auto" role="img" aria-label="Distribution bar chart">${rowsSvg}</svg>`;
  };

  return `<div class="page-head">
    <div>
      <div class="eyebrow">TELEMETRY / ENGINEERING ANALYTICS</div>
      <h1 class="page-title">${esc(t('charts'))}</h1>
      <p class="page-subtitle">Real-time metrics derived from ${la.metrics.files_analyzed} analyzed files (${la.metrics.total_lines} LOC) across ${history.length} stored scan(s). Click any file or severity to inspect.</p>
    </div>
    <div class="toolbar">
      <select class="select-small" id="chart-sev-filter" aria-label="Severity filter">
        <option value="all" ${state.chartSeverity==='all'?'selected':''}>Severity: All</option>
        ${['critical','high','medium','low','info'].map(s => `<option value="${s}" ${state.chartSeverity===s?'selected':''}>${s}</option>`).join('')}
      </select>
      <select class="select-small" id="chart-cat-filter" aria-label="Category filter">
        <option value="all" ${state.chartCategory==='all'?'selected':''}>Category: All</option>
        ${categories.map(c => `<option value="${esc(c)}" ${state.chartCategory===c?'selected':''}>${esc(c)}</option>`).join('')}
      </select>
      <button class="btn btn-secondary" data-action="refresh-dashboard">${esc(t('refresh'))}</button>
    </div>
  </div>

  <div class="grid grid-4" style="margin-bottom:16px">
    ${statsCard('Health Score', `${healthScore}/100`, 'spark')}
    ${statsCard('Issue Density', `${density}/kLOC`, 'scan')}
    ${statsCard('Weighted Risk', totalRiskPts.toFixed(1), 'orbit')}
    ${statsCard('Files / Edges', `${la.metrics.files_analyzed} / ${graphEdges.length}`, 'graph')}
  </div>

  <div class="tabs" role="tablist">${tabs.map(([key,label])=>`<button class="tab ${state.chartType===key?'active':''}" role="tab" aria-selected="${state.chartType===key}" data-chart="${key}">${label}</button>`).join('')}</div>

  <div class="grid grid-2" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">1. Findings over time</h2><span class="pill">${history.length} scans</span></div>
      ${renderTrend(history)}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">2. Findings by severity</h2><span class="pill">${filtered.length} matched</span></div>
      ${renderDonut(sevCounts)}
    </section>
  </div>

  <div class="grid grid-3" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">3. Findings by category</h2><span class="tiny muted">${Object.keys(catCounts).length} categories</span></div>
      ${renderSvgBars(Object.entries(catCounts), '#a88bff', 'category')}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">4. Findings by language</h2><span class="tiny muted">${Object.keys(langMap).length} langs</span></div>
      ${renderSvgBars(Object.entries(langFindings), '#6de5ed')}
      <div style="margin-top:8px">${renderLanguageBars(langMap)}</div>
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">5. Hotspot files</h2><span class="tiny muted">Click bar to inspect</span></div>
      ${renderSvgBars(topFiles, '#f4bc71', 'file')}
    </section>
  </div>

  <div class="grid grid-3" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">6 &amp; 7. Risk &amp; Issue density</h2><span class="badge info">${density} / 1k LOC</span></div>
      <div class="score"><span>Weighted Risk Score</span><strong>${totalRiskPts.toFixed(1)} pts</strong></div>
      <div class="score"><span>Critical + High Share</span><strong>${filtered.length ? Math.round(((sevCounts.critical + sevCounts.high) / filtered.length) * 100) : 0}%</strong></div>
      <div class="score"><span>Total Source LOC</span><strong>${la.metrics.total_lines || 0}</strong></div>
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">8. Project health over time</h2><span class="pill">${healthScore}/100</span></div>
      ${healthSeries.length ? `
        <svg class="chart-svg" viewBox="0 0 360 150" role="img" aria-label="Health over time" style="min-height:150px">
          <line x1="32" y1="20" x2="340" y2="20" stroke="rgba(160,190,235,0.12)" stroke-dasharray="3 3"/>
          <line x1="32" y1="68" x2="340" y2="68" stroke="rgba(160,190,235,0.12)" stroke-dasharray="3 3"/>
          <line x1="32" y1="115" x2="340" y2="115" stroke="#263750"/>
          <text x="26" y="23" text-anchor="end" fill="#8b9ab2" font-size="9" font-family="DM Mono">100</text>
          <text x="26" y="71" text-anchor="end" fill="#8b9ab2" font-size="9" font-family="DM Mono">50</text>
          <text x="26" y="118" text-anchor="end" fill="#8b9ab2" font-size="9" font-family="DM Mono">0</text>
          ${healthSeries.length === 1
            ? `<circle cx="186" cy="${115 - (healthSeries[0].val / 100) * 95}" r="7" fill="#7de0b0"><title>Baseline: ${healthSeries[0].val}/100</title></circle><text x="186" y="136" text-anchor="middle" fill="#8b9ab2" font-size="10">Baseline: ${healthSeries[0].val}/100</text>`
            : `<polyline points="${healthSeries.map((pt, i) => `${36 + (i / (healthSeries.length - 1)) * 300},${115 - (pt.val / 100) * 95}`).join(' ')}" fill="none" stroke="#7de0b0" stroke-width="2.5" stroke-linecap="round"/>` +
              healthSeries.map((pt, i) => `<circle cx="${36 + (i / (healthSeries.length - 1)) * 300}" cy="${115 - (pt.val / 100) * 95}" r="3.5" fill="#7de0b0"><title>${esc(pt.label)}: ${pt.val}/100 (${pt.total} findings)</title></circle><text x="${36 + (i / (healthSeries.length - 1)) * 300}" y="134" text-anchor="middle" fill="#8b9ab2" font-size="9" font-family="DM Mono">${esc(pt.label)}</text>`).join('')
          }
        </svg>` : `<p class="tiny muted">No health history yet.</p>`}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">9 &amp; 10. Complexity &amp; Maintainability</h2></div>
      ${fileEntries.length ? renderSvgBars(Object.entries(compBuckets), '#6b92ff') : `<p class="tiny muted">File-level LOC breakdown unavailable.</p>`}
      <div class="score" style="margin-top:8px"><span>Syntax / Parse errors</span><strong>${parseErrors}</strong></div>
      <div class="score"><span>Import cycles (ARCH-CYCLE)</span><strong>${archCycles}</strong></div>
      <div class="score"><span>High fan-in hubs (≥4)</span><strong>${highHubs}</strong></div>
    </section>
  </div>

  <div class="grid grid-2" style="margin-bottom:16px">
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">11 &amp; 12. Scan comparison &amp; Finding diff</h2><span class="tiny muted">${prevScan ? `Scan #${prevScan.id} → #${currScan.id}` : 'Baseline only'}</span></div>
      ${prevScan ? `
        <div class="grid grid-3" style="gap:10px;margin-bottom:12px">
          <div class="score"><span class="badge critical">New</span><strong>+${newCount}</strong></div>
          <div class="score"><span class="badge success">Fixed</span><strong>-${fixedCount}</strong></div>
          <div class="score"><span class="badge info">Recurring</span><strong>${recurCount}</strong></div>
        </div>
        <div class="score"><span>Previous scan findings</span><strong>${prevScan.total_findings ?? '—'}</strong></div>
        <div class="score"><span>Latest scan findings</span><strong>${currScan.total_findings ?? '—'}</strong></div>
      ` : `<p class="tiny muted">Only 1 scan recorded so far. Run a second analysis after applying fixes to compare new, fixed, and recurring findings.</p>`}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">13. Dependency statistics</h2><span class="tiny muted">${graphNodes.length} nodes</span></div>
      <div class="score"><span>Internal module edges</span><strong>${intEdges}</strong></div>
      <div class="score"><span>External package edges</span><strong>${extEdges}</strong></div>
      ${topHubs.length ? `<div style="margin-top:8px">${topHubs.map(h => `<div class="score chart-clickable" data-chart-nav="graph" data-val="${esc(h.id)}"><span class="mono">${esc(h.label)}</span><strong>in:${h.fan_in||0} / out:${h.fan_out||0}</strong></div>`).join('')}</div>` : `<p class="tiny muted">No dependency hubs found.</p>`}
    </section>
  </div>

  <div class="grid grid-2">
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">14. Decision Lab scenario comparison</h2><a class="btn btn-ghost btn-small" href="${appPath('scenarios')}">${esc(t('scenarios'))}</a></div>
      ${scenarios.length ? scenarios.slice(0, 5).map(s => `
        <div class="score">
          <span style="max-width:55%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(s.title)}</span>
          <strong>C:${score(s.complexity)} · R:${score(s.risk)} · M:${score(s.maintainability)}</strong>
        </div>`).join('') : `<p class="tiny muted">No scenarios generated yet. Visit Scenarios to compare architectural options.</p>`}
    </section>
    <section class="panel panel-pad">
      <div class="section-row"><h2 class="panel-title">15. Fix effectiveness &amp; Verification</h2><a class="btn btn-ghost btn-small" href="${appPath('history')}">${esc(t('history'))}</a></div>
      <div class="score"><span>Applied fixes (active)</span><strong>${appliedActive}</strong></div>
      <div class="score"><span>Reverted fixes</span><strong>${revertedCount}</strong></div>
      <div class="score"><span>Test runs (passed / total)</span><strong>${passedRuns} / ${runs.length}</strong></div>
    </section>
  </div>`;
}
function renderBars(values) { const max=Math.max(1,...Object.values(values)); return Object.entries(values).map(([k,v])=>`<div class="score"><span>${severityBadge(k)}</span><div style="flex:1;margin:0 12px"><div class="progress"><span style="width:${v/max*100}%"></span></div></div><strong>${v}</strong></div>`).join('') || `<p class="muted tiny">No findings.</p>`; }
function renderDonut(values) { const palette={critical:'#ff8492',high:'#f4bc71',medium:'#a88bff',low:'#6de5ed',info:'#7de0b0'}; const items=Object.entries(values),total=items.reduce((n,[,v])=>n+Number(v||0),0)||1; let offset=0; const arcs=items.map(([name,value])=>{const len=Number(value||0)/total*100;const p=`<circle cx="70" cy="70" r="52" fill="none" stroke="${palette[name]||'#8b9ab2'}" stroke-width="16" stroke-dasharray="${len*3.27} 327" stroke-dashoffset="-${offset*3.27}" transform="rotate(-90 70 70)"/>`;offset+=len;return p;}).join('');return `<div class="grid grid-2" style="align-items:center"><svg viewBox="0 0 140 140" role="img" aria-label="${total} findings by severity">${arcs}<text x="70" y="68" text-anchor="middle" fill="#edf4ff" font-size="22" font-family="DM Mono">${total}</text><text x="70" y="86" text-anchor="middle" fill="#8b9ab2" font-size="9">FINDINGS</text></svg><div>${items.map(([k,v])=>`<div class="score"><span>${severityBadge(k)}</span><strong>${v}</strong></div>`).join('')}</div></div>`; }
function renderLanguageBars(values) { return Object.entries(values).map(([k,v])=>`<div class="score"><span>${esc(k)}</span><div style="flex:1;margin:0 12px"><div class="progress"><span style="width:${Math.min(100,(v.files||0)/Math.max(1,...Object.values(values).map(x=>x.files||0))*100)}%"></span></div></div><strong>${v.files||0}</strong></div>`).join('') || `<p class="muted tiny">No language data.</p>`; }
function renderHistory() { return `<div class="page-head"><div><div class="eyebrow">CHANGE LOG / FIXES</div><h1 class="page-title">${esc(t('history'))}</h1><p class="page-subtitle">Every applied change keeps its original content available for review and revert.</p></div><div class="toolbar">${state.projectId ? `<button class="btn btn-download" data-action="download-project" data-id="${state.projectId}" data-name="${esc(selectedProject()?.name || 'project')}">${icon('download')} ${state.lang==='ar'?'تحميل ZIP المعدل':'Download Modified ZIP'}</button>` : ''}</div></div><section class="panel panel-pad">${state.fixes.length ? state.fixes.map((f)=>`<article class="finding"><div class="finding-top">${severityBadge(f.severity||'info')}<div style="flex:1"><div class="finding-title">${esc(f.title||f.file_path)}</div><div class="finding-meta"><span>${esc(f.file_path)}</span><span>${fmtDate(f.created_at)}</span>${f.reverted?'<span>REVERTED</span>':''}</div></div>${!f.reverted?`<button class="btn btn-danger btn-small" data-action="revert-fix" data-id="${f.id}">${esc(t('back'))}</button>`:''}</div><p class="details">${esc(f.explanation||f.problem||'')}</p>${f.diff?`<details><summary class="tiny">Diff</summary><pre class="code">${esc(f.diff)}</pre></details>`:''}</article>`).join('') : emptyView(t('empty'), 'Applied AI fixes will be recorded here.')}</section><section class="panel panel-pad" style="margin-top:16px"><div class="section-row"><h2 class="panel-title">${esc(t('allSessionFixes'))}</h2></div>${state.allFixes?.length?`<div class="table-wrap"><table><thead><tr><th>Project</th><th>File</th><th>Change</th><th>Time</th></tr></thead><tbody>${state.allFixes.map(f=>`<tr><td>${esc(f.project)}</td><td>${esc(f.file_path)}</td><td>${esc(f.title||'Applied fix')}</td><td>${fmtDate(f.created_at)}</td></tr>`).join('')}</tbody></table></div>`:`<p class="tiny muted">No other session fixes.</p>`}</section>`; }
function renderSettings() { 
  const a = state.ai; 
  const currentProvider = a?.preference?.provider === 'local' ? 'local' : 'openai';
  const currentModel = a?.preference?.model || (currentProvider === 'local' ? 'ml-engine-v1' : 'gemini-3.5-flash-lite');
  const modelsMap = a?.provider_models || {
    openai: [
      { id: 'gemini-3.5-flash-lite', name: 'Google Gemini 3.5 Flash-Lite (Verified · Fast & Free)' },
      { id: 'gemini-3.5-flash', name: 'Google Gemini 3.5 Flash (Verified · Balanced)' }
    ],
    local: [
      { id: 'ml-engine-v1', name: 'Local AI Engine v1 (TF-IDF + PageRank + Monte Carlo · Offline)' }
    ]
  };
  const activeModels = modelsMap[currentProvider] || modelsMap.openai;
  const activeIsLocal = String(a?.active || '').startsWith('local');

  return `<div class="page-head"><div><div class="eyebrow">SYSTEM / OPERATOR</div><h1 class="page-title">${esc(t('settings'))}</h1><p class="page-subtitle">Configure verified AI engines and interface preferences. Secrets stay securely on the server.</p></div></div><div class="settings-grid"><aside class="panel panel-pad"><div class="panel-kicker">PREFERENCES</div><h2 class="panel-title" style="margin-top:10px">AI Engine</h2><p class="tiny muted">Choose between verified Google Gemini Cloud API or the 100% offline Local AI Engine.</p><hr style="border:0;border-top:1px solid var(--line);margin:18px 0"/><div class="panel-kicker">INTERFACE</div><p class="tiny muted">Choose English, Arabic, French, or Spanish with the language menu in the top bar.</p><div class="field" style="margin-top:18px"><label><input type="checkbox" data-auto-rescan ${localStorage.getItem('oracle.autoRescan')==='true'?'checked':''}/> Automatically re-run analysis after applying a fix</label></div><div class="panel-kicker" style="margin-top:18px">PLATFORM DATABASE</div><p class="tiny muted" style="line-height:1.55">PROJECT ORACLE stores its platform data (user accounts, permissions, projects, analyses, test plans, test runs, and audit events) in Supabase PostgreSQL. Analyzed repositories keep their own source files on the server workspace.</p></aside><section class="panel panel-pad"><div class="section-row"><div><div class="panel-kicker">ACTIVE AI ENGINE</div><h2 class="panel-title">Provider &amp; Model Selection</h2></div><span class="badge ${activeIsLocal?'info':'success'}">● ${esc(a?.active || 'Ready')}</span></div>${a ? `<form data-form="settings"><div class="field"><label for="provider">${esc(t('provider'))}</label><select class="select" id="provider" name="provider"><option value="openai" ${currentProvider==='openai'?'selected':''}>Google Gemini (Cloud Live API · Verified)</option><option value="local" ${currentProvider==='local'?'selected':''}>Local AI Engine (Offline ML/OR · Zero Keys)</option></select></div><div class="field"><label for="model">${esc(t('model'))}</label><select class="select" id="model" name="model">${activeModels.map(m=>`<option value="${esc(m.id)}" ${currentModel===m.id?'selected':''}>${esc(m.name)}</option>`).join('')}</select></div><div class="field"><label for="language">${esc(t('language'))}</label><select class="select" data-lang>${Object.entries(LANGS).map(([k,v])=>`<option value="${k}" ${state.lang===k?'selected':''}>${v}</option>`).join('')}</select></div><div class="toolbar"><button class="btn btn-primary" type="submit">${esc(t('save'))}</button><button class="btn btn-secondary" type="button" data-action="test-ai">${esc(t('testConnection'))}</button></div></form><div class="alert info" style="margin-top:17px">${esc(a.data_sent || 'Prompts are redacted and sent server-side. Provider keys are never shown in the browser.')}</div>` : loadingView()}</section></div>`; 
}
function renderSignedOut() { return `<main class="auth-layout"><section class="auth-visual"><a class="brand" href="/"><img src="/oracle.svg" alt=""/><span>PROJECT ORACLE<small>SESSION CLOSED</small></span></a>${scene()}</section><section class="auth-form-wrap"><div class="auth-form panel panel-pad"><div class="eyebrow">SESSION CLOSED / 01</div><h1>${esc(t('signout'))}</h1><p class="page-subtitle">Your session data has been cleared from this tab.</p><a class="btn btn-primary" href="/login">${icon('arrow')}${esc(t('signIn'))}</a></div></section></main>`; }

async function viewFor(route) {
  state.error='';
  if (route === '/') return renderLanding();
  if (route === '/login') return renderAuth('login');
  if (route === '/signup') return renderAuth('signup');
  if (route === '/signed-out') return renderSignedOut();
  if (!state.user) {
    if (getToken() && state.authUnavailable) return `<main class="auth-form-wrap"><section class="auth-form panel panel-pad" aria-labelledby="offline-title"><div class="eyebrow">${esc(t('offline'))}</div><h1 id="offline-title">${esc(t('offline'))}</h1><p class="page-subtitle">${esc(state.error || 'Reconnect to the Oracle server to verify this session.')}</p><div class="toolbar" style="margin-top:20px"><button class="btn btn-primary" data-action="reload">${esc(t('retry'))}</button><button class="btn btn-ghost" data-action="signout">${esc(t('signout'))}</button></div></section></main>`;
    history.replaceState({},'', '/login'); return renderAuth('login');
  }
  const key=route.replace('/app/','');
  if (key === 'projects') return renderShell(renderProjects(), 'projects');
  if (!state.projectId) return renderShell(noProjectPage(), key);
  if (!state.project) await safeLoad(loadProjectData);
  if (key === '' || route === '/app') { state.dashboard = await safeLoad(()=>api.get(`/projects/${state.projectId}/dashboard`)); return renderShell(renderDashboard(), ''); }
  if (key === 'analysis') { const jobs=await safeLoad(()=>api.get(`/projects/${state.projectId}/analyses`),[]); const latest=jobs?.find(x=>x.status==='completed')||jobs?.[0]; state.analysis=latest?.findings ? latest : latest?.id ? await safeLoad(()=>api.get(`/projects/${state.projectId}/analyses/${latest.id}`),latest) : latest||state.analysis; return renderShell(renderAnalysis(),'analysis'); }
  if (key === 'improvements') {
    const [impData, jobs] = await Promise.all([
      safeLoad(() => api.get(`/projects/${state.projectId}/improvements`), { items: [], counts: {}, total: 0, latest_health_score: null }),
      state.analysis ? Promise.resolve(null) : safeLoad(() => api.get(`/projects/${state.projectId}/analyses`), []),
    ]);
    state.improvementsData = impData || { items: [], counts: {}, total: 0, latest_health_score: null };
    if (!state.analysis && Array.isArray(jobs)) {
      const latest = jobs.find(x => x.status === 'completed') || jobs[0];
      if (latest) state.analysis = latest;
    }
    return renderShell(renderImprovements(), 'improvements');
  }
  if (key === 'scenarios') { state.scenarios=await safeLoad(()=>api.get(`/projects/${state.projectId}/scenarios`),[]); return renderShell(renderScenarios(),'scenarios'); }
  if (key === 'requirements') { const [requirements,trace]=await Promise.all([safeLoad(()=>api.get(`/projects/${state.projectId}/requirements`),[]),safeLoad(()=>api.get(`/projects/${state.projectId}/traceability`),[])]);state.requirements=requirements;state.traceability=Array.isArray(trace)?trace:(trace?.rows||[]); return renderShell(renderRequirements(),'requirements'); }
  if (key === 'tests') {
    const [plan, runs, diag, plans] = await Promise.all([
      safeLoad(() => api.get(`/projects/${state.projectId}/test-plan`, { fresh: true })),
      safeLoad(() => api.get(`/projects/${state.projectId}/test-runs`, { fresh: true }), []),
      safeLoad(() => api.get(`/system/sandbox/diagnostics?project_id=${state.projectId}`, { fresh: true }), null),
      safeLoad(() => api.get(`/projects/${state.projectId}/test-plans`, { fresh: true }), []),
    ]);
    state.testPlan = plan;
    state.testRuns = runs || [];
    state.sandboxDiag = diag;
    state.testPlans = Array.isArray(plans) ? plans : [];
    if (state.testPlans.length && !state.testPlans.some(tp => tp.id === state.activeTestPlanId)) {
      state.activeTestPlanId = state.testPlans[0].id;
    }
    if (state.user?.is_superuser && !state.repairJob) {
      const latestRepair = await safeLoad(() => api.get('/system/sandbox/repair'), null);
      if (latestRepair?.job) state.repairJob = latestRepair.job;
    }
    syncTestPolling();
    syncRepairPolling();
    return renderShell(renderTests(), 'tests');
  }
  if (key === 'graph') {
    const [graph, jobs] = await Promise.all([
      safeLoad(()=>api.get(`/projects/${state.projectId}/graph`), null),
      safeLoad(()=>api.get(`/projects/${state.projectId}/analyses`), []),
    ]);
    state.graph = graph;
    const latest = jobs?.find(x=>x.status==='completed')||jobs?.[0];
    if (latest?.id && (!state.analysis || state.analysis.id !== latest.id)) {
      state.analysis = await safeLoad(()=>api.get(`/projects/${state.projectId}/analyses/${latest.id}`), latest);
    }
    return renderShell(renderGraph(),'graph');
  }
  if (key === 'charts') {
    const [dashboard, jobs, graph, scenarios, testRuns, fixes] = await Promise.all([
      safeLoad(()=>api.get(`/projects/${state.projectId}/dashboard`)),
      safeLoad(()=>api.get(`/projects/${state.projectId}/analyses`), []),
      safeLoad(()=>api.get(`/projects/${state.projectId}/graph`), null),
      safeLoad(()=>api.get(`/projects/${state.projectId}/scenarios`), []),
      safeLoad(()=>api.get(`/projects/${state.projectId}/test-runs`), []),
      safeLoad(()=>api.get(`/projects/${state.projectId}/fixes`), []),
    ]);
    state.dashboard = dashboard;
    state.analyses = jobs || [];
    state.graph = graph;
    state.scenarios = scenarios || [];
    state.testRuns = testRuns || [];
    state.fixes = fixes || [];
    const latest = jobs?.find(x=>x.status==='completed')||jobs?.[0];
    if (latest?.id) {
      state.analysis = await safeLoad(()=>api.get(`/projects/${state.projectId}/analyses/${latest.id}`), latest);
    } else {
      state.analysis = null;
    }
    return renderShell(renderCharts(),'charts');
  }
  if (key === 'history') { state.fixes=await safeLoad(()=>api.get(`/projects/${state.projectId}/fixes`),[]); const since=sessionStorage.getItem('oracle.sessionStart'); state.allFixes=await safeLoad(()=>api.get(`/fixes/mine${since?`?since=${encodeURIComponent(since)}`:''}`),[]); return renderShell(renderHistory(),'history'); }
  if (key === 'settings') { state.ai=await safeLoad(()=>api.get('/settings/ai')); return renderShell(renderSettings(),'settings'); }
  return renderShell(renderDashboard(),'');
}

let renderToken=0;
function syncTestPolling(){const needsPolling=path()==='/app/tests'&&state.testRuns.some(r=>['queued','running'].includes(r.status));if(!needsPolling){if(testPoll){clearInterval(testPoll);testPoll=null;}return;}if(testPoll)return;testPoll=setInterval(async()=>{if(path()!=='/app/tests'||!state.projectId)return;try{const runs=await api.get(`/projects/${state.projectId}/test-runs`, { fresh: true });if(JSON.stringify(runs)!==JSON.stringify(state.testRuns)){state.testRuns=runs;render({ background: true });}}catch(e){state.error=e.message;render({ background: true });}},3000);}
function syncRepairPolling() {
  const job = state.repairJob;
  const needs = path() === '/app/tests' && job && job.status === 'running' && state.user?.is_superuser;
  if (!needs) {
    if (repairPoll) { clearInterval(repairPoll); repairPoll = null; }
    return;
  }
  if (repairPoll) return;
  repairPoll = setInterval(async () => {
    if (path() !== '/app/tests' || !state.repairJob?.job_id) return;
    try {
      const updated = await api.get(`/system/sandbox/repair/${state.repairJob.job_id}`);
      state.repairJob = updated;
      if (updated.status !== 'running') {
        clearInterval(repairPoll);
        repairPoll = null;
        const [plan, diag] = await Promise.all([
          safeLoad(() => api.get(`/projects/${state.projectId}/test-plan`)),
          safeLoad(() => api.get(`/system/sandbox/diagnostics?project_id=${state.projectId}`), null),
        ]);
        if (plan) state.testPlan = plan;
        if (diag) state.sandboxDiag = diag;
        toast(updated.status === 'completed' ? 'Sandbox environment repaired' : (updated.error || 'Sandbox repair failed'), updated.status === 'completed' ? 'success' : 'error');
      }
      render();
    } catch (e) {
      clearInterval(repairPoll);
      repairPoll = null;
      toast(e.message || 'Failed to check repair status', 'error');
    }
  }, 1200);
}
let lastHeaderScrollY = 0;
let headerScrollTicking = false;
let headerScrollBound = false;
function _syncHeaderVisibility() {
  const hdr = document.querySelector('#site-header');
  if (!hdr) return;
  const y = window.scrollY || document.documentElement.scrollTop || 0;
  if (y <= 24 || hdr.matches(':focus-within')) {
    hdr.classList.remove('header-hidden');
    lastHeaderScrollY = y;
    return;
  }
  const delta = y - lastHeaderScrollY;
  if (delta > 10 && y > 96) {
    hdr.classList.add('header-hidden');
    lastHeaderScrollY = y;
  } else if (delta < -8) {
    hdr.classList.remove('header-hidden');
    lastHeaderScrollY = y;
  }
}
function _initHeaderScroll() {
  if (headerScrollBound) return;
  headerScrollBound = true;
  lastHeaderScrollY = window.scrollY || 0;
  window.addEventListener('scroll', () => {
    if (headerScrollTicking) return;
    headerScrollTicking = true;
    requestAnimationFrame(() => {
      headerScrollTicking = false;
      _syncHeaderVisibility();
    });
  }, { passive: true });
}
let activeRouteController = null;
function skeletonDashboard() {
  const proj = selectedProject();
  return `<div class="page-head">
    <div>
      <div class="eyebrow">${esc(t('dashboard'))}${proj ? ` / ${esc(proj.name)}` : ''}</div>
      <h1 class="page-title">${esc(t('missionOverview'))}</h1>
      <div class="toolbar" style="margin-top:8px"><span class="sync-pill">Loading telemetry…</span></div>
    </div>
  </div>
  <div class="grid grid-4" style="margin-bottom:16px">
    ${[0,1,2,3].map(() => `<article class="panel stat-card"><div class="skeleton skeleton-line short"></div><div class="skeleton skeleton-metric"></div></article>`).join('')}
  </div>
  <div class="grid grid-2" style="margin-bottom:16px">
    <section class="panel panel-pad"><div class="skeleton skeleton-line short"></div><div class="skeleton skeleton-chart"></div></section>
    <section class="panel panel-pad"><div class="skeleton skeleton-line short"></div><div class="skeleton skeleton-chart"></div></section>
  </div>`;
}
function skeletonPage(activeKey) {
  const labelMap = { analysis: t('analysis'), improvements: t('improvements'), graph: t('graph'), scenarios: t('scenarios'), tests: t('tests'), requirements: t('requirements'), charts: t('charts'), history: t('history'), settings: t('settings') };
  const title = labelMap[activeKey] || t('dashboard');
  return `<div class="page-head">
    <div>
      <div class="eyebrow">ORBITAL WORKSPACE</div>
      <h1 class="page-title">${esc(title)}</h1>
      <div class="toolbar" style="margin-top:8px"><span class="sync-pill">Loading…</span></div>
    </div>
  </div>
  <div class="grid grid-2">
    <section class="panel panel-pad"><div class="skeleton skeleton-line med"></div><div class="skeleton skeleton-line"></div><div class="skeleton skeleton-chart"></div></section>
    <section class="panel panel-pad"><div class="skeleton skeleton-line short"></div><div class="skeleton skeleton-line med"></div><div class="skeleton skeleton-chart"></div></section>
  </div>`;
}
function _cachedContentForRoute(activeKey) {
  if (!state.projectId) return null;
  if (activeKey === '' && state.dashboard?.project?.id === state.projectId) return renderDashboard();
  if (activeKey === 'analysis' && state.analysis?.project_id === state.projectId) return renderAnalysis();
  if (activeKey === 'improvements' && state.improvementsData) return renderImprovements();
  if (activeKey === 'graph' && state.graph) return renderGraph();
  if (activeKey === 'scenarios' && state.scenarios?.length) return renderScenarios();
  if (activeKey === 'tests' && (state.testPlan || state.testRuns?.length)) return renderTests();
  if (activeKey === 'requirements' && state.requirements?.length) return renderRequirements();
  if (activeKey === 'charts' && state.dashboard?.project?.id === state.projectId && state.analysis) return renderCharts();
  if (activeKey === 'history' && state.fixes?.length) return renderHistory();
  if (activeKey === 'settings' && state.ai) return renderSettings();
  return null;
}
async function render(opts = {}) {
  const token = ++renderToken;
  const r = path();
  const reqProjectId = state.projectId;
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr';
  document.body.classList.toggle('rtl', state.lang === 'ar');
  if (activeRouteController && !opts.background) {
    try { activeRouteController.abort(); } catch {}
  }
  activeRouteController = new AbortController();
  if (state.user && r.startsWith('/app') && r !== '/app/projects' && !opts.background) {
    const activeKey = r === '/app' ? '' : r.replace('/app/', '');
    const cachedHtml = _cachedContentForRoute(activeKey);
    state.refreshing = true;
    document.querySelector('#app').innerHTML = renderShell(cachedHtml || (activeKey === '' ? skeletonDashboard() : skeletonPage(activeKey)), activeKey);
    bind();
  }
  const html = await viewFor(r);
  if (token === renderToken && reqProjectId === state.projectId) {
    state.refreshing = false;
    document.querySelector('#app').innerHTML = html;
    if (r === '/app/graph') requestAnimationFrame(drawGraph);
    bind();
  }
  _initHeaderScroll();
  _syncHeaderVisibility();
  syncTestPolling();
  syncRepairPolling();
  syncGitHubPolling();
  syncDashboardPolling();
}
let dashPoll = null;
function syncDashboardPolling() {
  const r = path();
  const attempt = state.dashboard?.latest_analysis_attempt;
  const needs = Boolean(state.user && (r === '/app' || r === '/app/') && state.projectId && (attempt?.status === 'pending' || attempt?.status === 'running' || state.dashboard?.project?.lifecycle_status === 'analyzing'));
  if (!needs) {
    if (dashPoll) { clearInterval(dashPoll); dashPoll = null; }
    return;
  }
  if (dashPoll) return;
  dashPoll = setInterval(async () => {
    if (document.hidden || !state.user || !state.projectId) return;
    try {
      const freshDash = await api.get(`/projects/${state.projectId}/dashboard`, { fresh: true });
      state.dashboard = freshDash;
      const st = freshDash?.latest_analysis_attempt?.status;
      if (st !== 'pending' && st !== 'running') {
        clearInterval(dashPoll);
        dashPoll = null;
        api.clearCache();
      }
      render({ background: true });
    } catch {}
  }, 2000);
}
let githubPoll = null;
function syncGitHubPolling() {
  const r = path();
  const activeProj = selectedProject();
  const needs = Boolean(state.user && ((r === '/app' && activeProj?.repository_type === 'git') || (r === '/app/projects' && state.projects.some(p => p.repository_type === 'git'))));
  if (!needs) {
    if (githubPoll) { clearInterval(githubPoll); githubPoll = null; }
    return;
  }
  if (githubPoll) return;
  githubPoll = setInterval(async () => {
    if (document.hidden || !state.user) return;
    try {
      const cur = path();
      if (cur === '/app' && state.projectId) {
        const st = await api.get(`/projects/${state.projectId}/sync-status`, { fresh: true });
        if (state.dashboard?.project && (st.commit !== state.dashboard.project.commit || st.reanalysis_required !== state.dashboard.project.reanalysis_required || st.sync_status !== state.dashboard.project.sync_status)) {
          api.clearCache();
          render({ background: true });
        }
      } else if (cur === '/app/projects') {
        const list = await api.get('/projects/', { fresh: true });
        if (JSON.stringify(list) !== JSON.stringify(state.projects)) {
          state.projects = list;
          render({ background: true });
        }
      }
    } catch {}
  }, 30000);
}
function _resetProjectViewState() { state.project = null; state.analysis = null; state.analyses = []; state.dashboard = null; state.graph = null; state.scenarios = []; state.testPlan = null; state.testRuns = []; state.testPlans = []; state.activeTestPlanId = null; state.improvementsData = null; state.improvementsFilter = 'all'; state.fixes = []; state.selectedGraphNode = null; }
function navigate(url) { history.pushState({},'',url); render(); window.scrollTo({top:0,behavior:'smooth'}); }

async function onAuth(form) { const data=Object.fromEntries(new FormData(form)); const error=document.querySelector('#form-error'); const button=form.querySelector('button[type=submit]'); button.disabled=true; button.innerHTML=loadingView('Connecting…'); try { const r=path()==='/signup'?await api.post('/auth/signup',data):await api.post('/auth/login',{email:data.email,password:data.password}); setToken(r.access_token); sessionStorage.setItem('oracle.sessionStart',new Date().toISOString()); state.user=r.user; state.projects=await api.get('/projects/'); state.projectId=state.projects[0]?.id||null; if(state.projectId) sessionStorage.setItem('oracle.project',String(state.projectId)); navigate('/app'); } catch(e) { error.innerHTML=`<div class="alert">${esc(e.message)}</div>`; button.disabled=false; button.innerHTML=icon('arrow')+esc(path()==='/signup'?t('signUp'):t('signIn')); } }
async function runAnalysis() { if(!state.projectId) return; setLoading(true); try { const job=await api.post(`/projects/${state.projectId}/analyses`); state.analysis=job; state.dashboard=null; toast('Analysis complete'); } catch(e) { state.error=e.message; toast(e.message,'error'); } finally { setLoading(false); render(); } }
async function syncProjectNow(id) {
  if (!id) return;
  try {
    toast('Checking GitHub for new commits…');
    const res = await api.post(`/projects/${id}/sync`);
    if (res?.project) {
      state.projects = state.projects.map(x => x.id === id ? res.project : x);
      if (state.projectId === id) {
        state.project = res.project;
        state.dashboard = null;
      }
    }
    if (res?.changed) toast('Repository synced — new commit detected. Re-run analysis to update findings.', 'success');
    else if (res?.error) toast(res.error, 'error');
    else toast('Repository is already up to date.', 'success');
    render();
  } catch (e) {
    toast(e.message || 'Sync failed', 'error');
  }
}
function createProject() { 
  openModal(t('createProject'),`<form data-form="project">
    <input type="hidden" name="source_mode" id="project-source-mode" value="git" />
    <div class="field"><label for="project-name">${esc(t('title'))}</label><input class="input" id="project-name" name="name" maxlength="120" placeholder="e.g. my-service" required /></div>
    <div class="field"><label for="project-description">${esc(t('description'))}</label><textarea class="textarea" id="project-description" name="description" maxlength="2000" placeholder="Optional project summary"></textarea></div>
    <div id="project-git-fields">
      <div class="field"><label for="project-url">GitHub Repository URL</label><input class="input" id="project-url" name="repository_url" type="url" placeholder="https://github.com/owner/repository" required /></div>
      <div class="field"><label for="project-branch">Branch <span class="muted">(optional)</span></label><input class="input" id="project-branch" name="branch" placeholder="main" /></div>
      <p class="tiny muted" style="margin:0 0 10px">Supports public HTTPS repositories (github.com, gitlab.com, bitbucket.org, codeberg.org). Private repositories require server-side token integration and will be rejected safely if inaccessible.</p>
      <div class="toolbar" style="margin-bottom:14px">
        <button type="button" class="btn btn-ghost btn-small" data-source-mode="zip">Don't have a GitHub URL? Upload ZIP instead.</button>
        <button type="button" class="btn btn-ghost btn-small" data-source-mode="empty">Or create an Empty Project</button>
      </div>
    </div>
    <div id="project-zip-fields" style="display:none">
      <div class="field"><label for="project-zip">Project ZIP Archive (.zip)</label><input class="input" id="project-zip" name="zip_file" type="file" accept=".zip,application/zip" /></div>
      <p class="tiny muted" style="margin:0 0 10px">Archives are validated and extracted safely inside isolated project storage.</p>
      <div class="toolbar" style="margin-bottom:14px">
        <button type="button" class="btn btn-ghost btn-small" data-source-mode="git">← Use GitHub Repository instead</button>
        <button type="button" class="btn btn-ghost btn-small" data-source-mode="empty">Or create an Empty Project</button>
      </div>
    </div>
    <div id="project-empty-fields" style="display:none">
      <div class="alert info" style="margin-bottom:12px">Creates an empty project workspace with no source files. You can connect a GitHub repository or upload a ZIP later.</div>
      <div class="toolbar" style="margin-bottom:14px">
        <button type="button" class="btn btn-ghost btn-small" data-source-mode="git">← Use GitHub Repository instead</button>
        <button type="button" class="btn btn-ghost btn-small" data-source-mode="zip">Upload ZIP instead</button>
      </div>
    </div>
    <div class="toolbar"><button class="btn btn-primary" type="submit" id="project-submit-btn">Connect &amp; Import</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div>
    <div data-modal-error style="margin-top:12px"></div>
  </form>`); 
}
function openUpdateSourceModal(id) {
  openModal('Change Source', `
    <div class="alert info" style="margin-bottom:14px">
      <strong>What happens when you change source:</strong><br/>
      Replacing the source will overwrite the current stored repository files for this project. Your historical analyses, Improvements, Test Plans, and Run History are preserved (though older line references may reflect the previous source until you re-run analysis).
    </div>
    <div class="field" style="margin-bottom:14px">
      <label style="display:flex;align-items:flex-start;gap:8px;cursor:pointer">
        <input type="checkbox" id="confirm-source-replace" />
        <span class="tiny">I understand this will replace the current repository files while preserving project history.</span>
      </label>
    </div>
    <form data-form="connect-git" data-project="${id}" data-require-confirm="true" style="margin-bottom:14px">
      <div class="field"><label for="git-url">GitHub Repository URL</label><input class="input" id="git-url" name="repository_url" type="url" placeholder="https://github.com/owner/repository" required /></div>
      <div class="field"><label for="git-branch">Branch (optional)</label><input class="input" id="git-branch" name="branch" placeholder="main" /></div>
      <button class="btn btn-primary btn-small" type="submit">Connect &amp; Replace Source</button>
      <div data-modal-error style="margin-top:10px"></div>
    </form>
    <hr style="border:0;border-top:1px solid var(--line);margin:14px 0"/>
    <label class="btn btn-secondary btn-small">${icon('upload')} Upload Replacement ZIP<input type="file" accept=".zip,application/zip" data-upload="${id}" data-require-confirm="true" hidden /></label>
  `);
}
async function downloadProject(id, name='project') {
  try {
    toast(state.lang==='ar'?'جارٍ تجهيز ملف ZIP...':'Preparing ZIP download…');
    const { blob, filename } = await api.download(`/projects/${id}/download`, `${name}.zip`);
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 4000);
    toast(state.lang==='ar'?'تم تحميل المشروع بنجاح':'Download started');
  } catch (e) {
    toast(e.message || 'Download failed', 'error');
    if (e instanceof ApiError && e.status === 401) render();
  }
}
async function uploadProject(id,file,requireConfirm=false) {
  if (requireConfirm) {
    const chk = document.querySelector('#confirm-source-replace');
    if (chk && !chk.checked) {
      toast('Please confirm source replacement first.', 'error');
      return;
    }
  }
  try {
    toast('Uploading and validating ZIP archive…');
    const p=await api.upload(`/projects/${id}/upload`,file);
    state.projects=state.projects.map((x)=>x.id===id?p:x);
    state.projectId=id;
    _resetProjectViewState();
    state.project=p;
    sessionStorage.setItem('oracle.project',String(id));
    closeModal();
    toast('ZIP archive imported');
    render();
  } catch(e){toast(e.message,'error');}
}
async function deleteProject(id) { if(!confirm('Delete this project and its repository?')) return; try { await api.del(`/projects/${id}`); state.projects=state.projects.filter((p)=>p.id!==id); state.projectId=state.projects[0]?.id||null; if(state.projectId) sessionStorage.setItem('oracle.project',String(state.projectId)); else sessionStorage.removeItem('oracle.project'); toast('Project deleted'); render(); } catch(e){toast(e.message,'error');} }
function _formatDiffHtml(diffText) {
  return String(diffText || '').split('\n').map(line => {
    const cls = line.startsWith('+') && !line.startsWith('+++') ? 'diff-add'
      : line.startsWith('-') && !line.startsWith('---') ? 'diff-del'
      : line.startsWith('@@') ? 'diff-hunk' : '';
    return cls ? `<span class="${cls}">${esc(line)}</span>` : esc(line);
  }).join('\n');
}
async function cancelFixJob() {
  if (fixPollTimer) { clearTimeout(fixPollTimer); fixPollTimer = null; }
  if (activeFixTask && state.projectId) {
    try { await api.post(`/projects/${state.projectId}/fix-jobs/${activeFixTask}/cancel`); } catch {}
  }
  activeFixTask = null;
  closeModal();
  toast(state.lang==='ar'?'تم إلغاء توليد الإصلاح':'Fix generation cancelled', 'error');
}
async function generateFix(jobId,index) {
  if (activeFixTask) return;
  openModal('Generating Fix…', `<div id="fix-progress-box">${loadingView('Starting AI fix job…')}</div><div class="toolbar" style="margin-top:16px"><button type="button" class="btn btn-danger btn-small" data-action="cancel-fix-job">${esc(t('cancel'))}</button></div>`);
  try {
    const started = await api.post(`/projects/${state.projectId}/analyses/${jobId}/fix/${index}/start`);
    activeFixTask = started.task_id;
    const deadline = Date.now() + 65000;
    const poll = async () => {
      if (!activeFixTask) return;
      if (Date.now() > deadline) {
        await cancelFixJob();
        toast('Fix generation timed out after 65s', 'error');
        return;
      }
      try {
        const st = await api.get(`/projects/${state.projectId}/fix-jobs/${activeFixTask}`, { timeoutMs: 15000 });
        const box = document.querySelector('#fix-progress-box');
        if (box) box.innerHTML = loadingView(st.stage || 'Working…');
        if (st.status === 'completed' && st.result) {
          activeFixTask = null;
          const result = st.result;
          pendingFix = { jobId, index, result };
          const safety = result.safety || {};
          const blocked = Boolean(safety.blocked);
          const warnHtml = (safety.warnings || []).map(w => `<div>${esc(w)}</div>`).join('');
          openModal('Fix preview', `
            <p class="details">${esc(result.explanation || 'Review the proposed diff before applying it.')}</p>
            ${blocked ? `<div class="alert" style="margin-bottom:12px"><strong>Patch blocked by safety validator:</strong>${warnHtml}</div>` : (result.syntax_warning ? `<div class="alert" style="margin-bottom:12px">${esc(result.syntax_warning)}</div>` : '')}
            <div class="toolbar" style="margin-bottom:12px">
              <span class="pill">${esc(result.source || 'provider')}</span>
              <span class="pill">${Math.round((result.confidence || 0) * 100)}% confidence</span>
              <span class="pill mono">${esc(result.file_path || '')}</span>
              ${safety.lines_added != null ? `<span class="badge success">+${safety.lines_added}</span><span class="badge ${blocked?'critical':'info'}">-${safety.lines_deleted} lines</span>` : ''}
            </div>
            <pre class="code">${result.diff ? _formatDiffHtml(result.diff) : esc(result.fixed_content)}</pre>
            <div class="toolbar" style="margin-top:16px">
              <button class="btn btn-primary" data-action="apply-fix" ${blocked?'disabled':''}>${esc(t('apply'))}</button>
              <button class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button>
            </div>
          `);
          return;
        }
        if (st.status === 'failed' || st.status === 'cancelled') {
          activeFixTask = null;
          closeModal();
          toast(st.error || 'Fix generation failed', 'error');
          return;
        }
        fixPollTimer = setTimeout(poll, 800);
      } catch (e) {
        activeFixTask = null;
        closeModal();
        toast(e.message || 'Fix status check failed', 'error');
      }
    };
    fixPollTimer = setTimeout(poll, 500);
  } catch (e) {
    activeFixTask = null;
    closeModal();
    toast(e.message, 'error');
  }
}
async function applyFix() { if(!pendingFix)return;const {jobId,index,result}=pendingFix;try { await api.post(`/projects/${state.projectId}/analyses/${jobId}/apply-fix/${index}`,{fixed_content:result.fixed_content,explanation:result.explanation||'',source:result.source||'',diff:result.diff||''}); pendingFix=null;closeModal();toast('Fix applied and recorded');if(localStorage.getItem('oracle.autoRescan')==='true')await runAnalysis();else render(); } catch(e){toast(e.message,'error');} }
async function createScenario(form) { const change=new FormData(form).get('change'); try { const batch=await api.post(`/projects/${state.projectId}/scenarios`,{change_description:change}); state.scenarios=[...(batch.scenarios||[]),...state.scenarios]; toast('Scenarios generated'); render(); } catch(e){toast(e.message,'error');} }
function newRequirement() { openModal(t('newRequirement'),`<form data-form="requirement"><div class="field"><label for="req-title">${esc(t('title'))}</label><input class="input" id="req-title" name="title" minlength="3" maxlength="200" required /></div><div class="field"><label for="req-description">${esc(t('description'))}</label><textarea class="textarea" id="req-description" name="description" minlength="3" maxlength="4000" required></textarea></div><div class="field"><label for="req-criteria">Acceptance criteria</label><textarea class="textarea" id="req-criteria" name="acceptance_criteria" maxlength="4000"></textarea></div><div class="field"><label for="req-priority">${esc(t('priority'))}</label><select class="select" id="req-priority" name="priority"><option>medium</option><option>low</option><option>high</option><option>critical</option></select></div><div class="toolbar"><button class="btn btn-primary">${esc(t('create'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error></div></form>`); }
function addManualTest(id) { openModal('Add test case',`<form data-form="manual-test" data-requirement="${id}"><div class="field"><label>Test title</label><input class="input" name="title" minlength="3" maxlength="200" required /></div><div class="field"><label>Test type</label><select class="select" name="kind"><option>positive</option><option>negative</option><option>boundary</option><option>security</option></select></div><div class="field"><label>Steps</label><textarea class="textarea" name="steps"></textarea></div><div class="field"><label>Expected result</label><textarea class="textarea" name="expected_result"></textarea></div><div class="toolbar"><button class="btn btn-primary">${esc(t('create'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error></div></form>`); }
async function suggestTests(id) { try { await api.post(`/projects/${state.projectId}/requirements/${id}/suggest-tests`); toast('Test suggestions added'); render(); } catch(e){toast(e.message,'error');} }
async function reviewTest(id,status) { try { await api.patch(`/projects/${state.projectId}/test-cases/${id}`,{status}); toast('Test case updated'); render(); } catch(e){toast(e.message,'error');} }
function createTest() {
  const detected = state.testPlan?.detected || [];
  const tplan = _activeTestPlan();
  const approvedPlanCases = (tplan?.cases || []).filter((c) => c.review_status === 'approved' && c.executable);
  const hasApprovedPlan = approvedPlanCases.length > 0 && tplan && tplan.framework !== 'manual';
  const sandboxReady = Boolean(state.testPlan?.sandbox?.available && (state.sandboxDiag ? state.sandboxDiag.operational : true));
  const hasActiveRun = state.testRuns.some((r) => ['queued', 'running'].includes(r.status));
  if ((!detected.length && !hasApprovedPlan) || !sandboxReady || hasActiveRun || state.testCreating) return;
  const runOptions = [];
  if (hasApprovedPlan) {
    runOptions.push({ value: `plan:${tplan.id}:${tplan.framework}`, label: `Approved Test Plan #${tplan.id} (${tplan.framework} · ${approvedPlanCases.length} case(s))` });
  }
  detected.forEach((x) => {
    runOptions.push({ value: `detected:${x.framework}`, label: `Repository tests (${x.label})` });
  });
  openModal(t('runTests'), `<form data-form="create-test"><p class="details">Choose what to stage for execution. The run remains in <strong>Awaiting approval</strong> until you explicitly approve it.</p><div class="field"><label>Test target</label><select class="select" name="target">${runOptions.map(x => `<option value="${esc(x.value)}">${esc(x.label)}</option>`).join('')}</select></div><div class="toolbar"><button class="btn btn-primary" type="submit">${esc(t('create'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error></div></form>`);
}
async function approveTest(id) {
  if (state.testActionBusy[id]) return;
  state.testActionBusy[id] = true;
  render();
  try {
    const updated = await api.post(`/projects/${state.projectId}/test-runs/${id}/approve`);
    if (updated) state.testRuns = state.testRuns.map(r => r.id === id ? updated : r);
    toast('Test run approved — executing in Docker sandbox');
  } catch (e) {
    toast(e.message, 'error');
  } finally {
    delete state.testActionBusy[id];
    render();
  }
}
async function cancelTest(id) {
  if (state.testActionBusy[id]) return;
  state.testActionBusy[id] = true;
  render();
  try {
    await api.post(`/projects/${state.projectId}/test-runs/${id}/cancel`);
    toast('Test run cancelled');
  } catch (e) {
    toast(e.message, 'error');
  } finally {
    delete state.testActionBusy[id];
    render();
  }
}
async function retryDiagnostics() {
  state.diagLoading = true;
  render();
  try {
    const [plan, diag] = await Promise.all([
      api.get(`/projects/${state.projectId}/test-plan`),
      api.get(`/system/sandbox/diagnostics?project_id=${state.projectId}`),
    ]);
    state.testPlan = plan;
    state.sandboxDiag = diag;
    toast(diag.operational ? 'Sandbox verified as ready' : 'Diagnostics refreshed', diag.operational ? 'success' : 'info');
  } catch (e) {
    toast(e.message || 'Diagnostics check failed', 'error');
  } finally {
    state.diagLoading = false;
    render();
  }
}
async function repairSandbox() {
  if (!state.user?.is_superuser) {
    toast('Administrator privileges are required to repair the sandbox environment.', 'error');
    return;
  }
  try {
    const includeNode = Boolean(state.sandboxDiag?.node_needed);
    const job = await api.post('/system/sandbox/repair', {
      include_node: includeNode,
      project_id: state.projectId || null,
    });
    state.repairJob = job;
    toast('Sandbox environment repair started');
    render();
  } catch (e) {
    toast(e.message || 'Could not start sandbox repair', 'error');
  }
}
async function generateTestPlan() {
  if (state.planGenerating || !state.projectId) return;
  state.planGenerating = true;
  render();
  try {
    const plan = await api.post(`/projects/${state.projectId}/test-plans/generate`, { analysis_id: state.analysis?.id || null });
    state.testPlans = [plan, ...(state.testPlans || []).filter((p) => p.id !== plan.id)];
    state.activeTestPlanId = plan.id;
    toast(`Generated test plan with ${plan.cases?.length || 0} case(s)`);
  } catch (e) {
    toast(e.message || 'Failed to generate test plan', 'error');
  } finally {
    state.planGenerating = false;
    render();
  }
}
async function updateCaseDecision(planId, caseId, reviewStatus) {
  if (state.caseBusyId) return;
  state.caseBusyId = caseId;
  render();
  try {
    const updated = await api.patch(`/projects/${state.projectId}/test-plans/${planId}/cases/${caseId}`, { review_status: reviewStatus });
    state.testPlans = (state.testPlans || []).map((tp) => tp.id !== planId ? tp : { ...tp, cases: (tp.cases || []).map((c) => c.id === caseId ? updated : c) });
    toast(`Test case ${reviewStatus}`);
  } catch (e) {
    toast(e.message || 'Failed to update test case', 'error');
  } finally {
    state.caseBusyId = null;
    render();
  }
}
async function bulkPlanDecision(planId, reviewStatus) {
  try {
    const updatedPlan = await api.post(`/projects/${state.projectId}/test-plans/${planId}/bulk-decision`, { review_status: reviewStatus });
    state.testPlans = (state.testPlans || []).map((tp) => tp.id === planId ? updatedPlan : tp);
    toast(`Updated executable cases to ${reviewStatus}`);
    render();
  } catch (e) {
    toast(e.message || 'Failed to update test plan', 'error');
  }
}
async function improvements() {
  if (state.improvementsGenerating || !state.analysis?.id) return;
  state.improvementsGenerating = true;
  render();
  try {
    await api.post(`/projects/${state.projectId}/analyses/${state.analysis.id}/improve`);
    state.improvementsData = await api.get(`/projects/${state.projectId}/improvements`);
    toast('Suggestions generated and saved');
  } catch (e) {
    toast(e.message || 'Failed to generate suggestions', 'error');
  } finally {
    state.improvementsGenerating = false;
    render();
  }
}
async function updateImprovementStatus(id, status) {
  if (state.improvementBusyId) return;
  state.improvementBusyId = id;
  render();
  try {
    await api.patch(`/projects/${state.projectId}/improvements/${id}`, { status });
    state.improvementsData = await api.get(`/projects/${state.projectId}/improvements`);
    toast(`Suggestion marked ${status.replace('_', ' ')}`);
  } catch (e) {
    toast(e.message || 'Failed to update suggestion', 'error');
  } finally {
    state.improvementBusyId = null;
    render();
  }
}
async function saveSettings(form) { const data=Object.fromEntries(new FormData(form)); try { state.ai=await api.put('/settings/ai',{provider:data.provider,model:data.model||null}); toast('Settings saved'); render(); } catch(e){toast(e.message,'error');} }
async function testAI(){ try { const r=await api.post('/settings/ai/test'); toast(r.message|| (r.ok?'Connection succeeded':'Connection failed'),r.ok?'success':'error'); } catch(e){toast(e.message,'error');} }
function _isValidGitUrl(raw) {
  return /^https:\/\/(github\.com|gitlab\.com|bitbucket\.org|codeberg\.org)\/[A-Za-z0-9._-]+\/[A-Za-z0-9._-]+(\.git)?\/?$/i.test(String(raw || '').trim());
}
async function connectGit(form){
  const data=Object.fromEntries(new FormData(form));
  const errBox = form.querySelector('[data-modal-error]');
  const btn = form.querySelector('button[type=submit], button.btn-primary');
  if (form.dataset.requireConfirm === 'true') {
    const chk = document.querySelector('#confirm-source-replace');
    if (chk && !chk.checked) {
      if (errBox) errBox.innerHTML = '<div class="alert">Please confirm source replacement before continuing.</div>';
      return;
    }
  }
  if (!_isValidGitUrl(data.repository_url)) {
    if (errBox) errBox.innerHTML = '<div class="alert">Enter a valid HTTPS repository URL (e.g. https://github.com/owner/repository).</div>';
    return;
  }
  if(btn) { btn.disabled = true; btn.innerHTML = loadingView('Cloning repository…'); }
  if(errBox) errBox.innerHTML = '';
  try{
    const p=await api.post(`/projects/${form.dataset.project||data.project_id}/connect-git`,{url:data.repository_url.trim(),branch:data.branch||null});
    state.projects=state.projects.map(x=>x.id===p.id?p:x);
    state.projectId=p.id;
    _resetProjectViewState();
    state.project=p;
    sessionStorage.setItem('oracle.project',String(p.id));
    closeModal();
    toast('GitHub repository imported');
    render();
  }catch(e){
    if(btn) { btn.disabled = false; btn.innerHTML = esc(t('importGit')); }
    if(errBox) errBox.innerHTML=`<div class="alert">${esc(e.message)}</div>`;
  }
}
function openGitModal(id){
  openModal(t('importGit'),`<form data-form="connect-git" data-project="${id}"><div class="field"><label for="git-url">GitHub Repository URL</label><input class="input" id="git-url" name="repository_url" type="url" placeholder="https://github.com/owner/repository" required /></div><div class="field"><label for="git-branch">Branch (optional)</label><input class="input" id="git-branch" name="branch" placeholder="main" /></div><div class="toolbar"><button class="btn btn-primary" type="submit">Connect &amp; Import</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error style="margin-top:12px"></div></form>`);
}
async function submitProject(form){
  if (state.projectSubmitting) return;
  const fd = new FormData(form);
  const mode = fd.get('source_mode') || 'git';
  const errBox = form.querySelector('[data-modal-error]');
  const btn = form.querySelector('button[type=submit], button.btn-primary');
  const prevBtnHtml = btn ? btn.innerHTML : '';
  if(errBox) errBox.innerHTML = '';
  state.projectSubmitting = true;
  if(btn) { btn.disabled = true; btn.innerHTML = loadingView(mode==='git'?'Importing from GitHub…':mode==='zip'?'Uploading ZIP…':'Creating project…'); }
  let createdId = null;
  try{
    const payload = {
      name: String(fd.get('name') || '').trim(),
      description: String(fd.get('description') || '').trim() || null,
    };
    if (!payload.name) throw new Error('Project name is required.');
    let zipFile = null;
    if (mode === 'git') {
      const url = String(fd.get('repository_url') || '').trim();
      const branch = String(fd.get('branch') || '').trim();
      if (!_isValidGitUrl(url)) throw new Error('Enter a valid HTTPS repository URL (e.g. https://github.com/owner/repository).');
      payload.repository_url = url;
      if (branch) payload.branch = branch;
    } else if (mode === 'zip') {
      zipFile = form.querySelector('#project-zip')?.files?.[0];
      if (!zipFile) throw new Error('Please select a .zip archive.');
      if (!zipFile.name.toLowerCase().endsWith('.zip')) throw new Error('Only .zip archives are supported.');
    }
    let project = await api.post('/projects/', payload, { timeoutMs: 90000 });
    createdId = project.id;
    if (mode === 'zip' && zipFile) {
      project = await api.upload(`/projects/${project.id}/upload`, zipFile);
    }
    state.projects=[project,...state.projects];
    state.projectId=project.id;
    _resetProjectViewState();
    state.project=project;
    sessionStorage.setItem('oracle.project',String(project.id));
    closeModal();
    toast(project.has_repository ? 'Project created and repository imported' : 'Empty project created');
    render();
  }catch(e){
    if (createdId && mode === 'zip') {
      try { await api.del(`/projects/${createdId}`); } catch {}
    }
    if(btn) { btn.disabled = false; btn.innerHTML = prevBtnHtml || esc(t('create')); }
    if(errBox) errBox.innerHTML=`<div class="alert">${esc(e.message)}</div>`;
  } finally {
    state.projectSubmitting = false;
  }
}
async function submitRequirement(form){const data=Object.fromEntries(new FormData(form));try{await api.post(`/projects/${state.projectId}/requirements`,{title:data.title,description:data.description,acceptance_criteria:data.acceptance_criteria||null,priority:data.priority});closeModal();toast('Requirement created');render();}catch(e){form.querySelector('[data-modal-error]').innerHTML=`<div class="alert">${esc(e.message)}</div>`;}}
async function submitManualTest(form){const data=Object.fromEntries(new FormData(form));try{await api.post(`/projects/${state.projectId}/requirements/${form.dataset.requirement}/tests`,data);closeModal();toast('Test case created');render();}catch(e){form.querySelector('[data-modal-error]').innerHTML=`<div class="alert">${esc(e.message)}</div>`;}}
async function submitCreateTest(form) {
  if (state.testCreating) return;
  const data = Object.fromEntries(new FormData(form));
  const raw = String(data.target || '');
  let framework = data.framework || 'pytest';
  let test_plan_id = null;
  if (raw.startsWith('plan:')) {
    const [, pid, fw] = raw.split(':');
    test_plan_id = Number(pid);
    framework = fw;
  } else if (raw.startsWith('detected:')) {
    framework = raw.slice('detected:'.length);
  }
  const btn = form.querySelector('button[type="submit"], button.btn-primary');
  state.testCreating = true;
  if (btn) { btn.disabled = true; btn.textContent = 'Creating…'; }
  try {
    const created = await api.post(`/projects/${state.projectId}/test-runs`, test_plan_id ? { framework, test_plan_id } : { framework });
    if (created) state.testRuns = [created, ...state.testRuns.filter(r => r.id !== created.id)];
    closeModal();
    toast('Test run created — click Approve in Run history to execute');
    await render();
    document.querySelector('#run-history-panel')?.scrollIntoView({ behavior: 'smooth', block: 'start' });
  } catch (e) {
    const err = form.querySelector('[data-modal-error]');
    if (err) err.innerHTML = `<div class="alert">${esc(e.message)}</div>`;
    if (btn) { btn.disabled = false; btn.textContent = t('create'); }
  } finally {
    state.testCreating = false;
  }
}
async function submitLinkTest(form){const linked_test_id=new FormData(form).get('linked_test_id');try{await api.patch(`/projects/${state.projectId}/test-cases/${form.dataset.id}`,{linked_test_id});toast('Test link saved');render();}catch(e){toast(e.message,'error');}}
async function deleteScenario(batch){try{await api.del(`/projects/${state.projectId}/scenarios/${encodeURIComponent(batch)}`);toast('Scenario batch deleted');render();}catch(e){toast(e.message,'error');}}
async function deleteTestCase(id){if(!confirm('Delete this test case?'))return;try{await api.del(`/projects/${state.projectId}/test-cases/${id}`);toast('Test case deleted');render();}catch(e){toast(e.message,'error');}}
async function browseFiles(id){try{const files=await api.get(`/projects/${id}/files`);openModal('Repository files',files.length?`<div class="table-wrap"><table><thead><tr><th>Path</th><th>Size</th></tr></thead><tbody>${files.map(f=>`<tr><td class="mono">${esc(f.path)}</td><td>${Math.round(f.size/1024)} KB</td></tr>`).join('')}</tbody></table></div>`:emptyView('No files','Upload a ZIP or connect a repository first.'));}catch(e){toast(e.message,'error');}}

let modalReturnFocus = null;
function bindModal(){
  const root=document.querySelector('#modal-root');
  root.querySelectorAll('[data-action="close-modal"]').forEach(el=>el.addEventListener('click',closeModal));
  root.querySelector('[data-action="apply-fix"]')?.addEventListener('click',applyFix);
  root.querySelector('[data-action="cancel-fix-job"]')?.addEventListener('click',cancelFixJob);
  root.querySelectorAll('[data-source-mode]').forEach(btn=>btn.addEventListener('click',()=>{
    const mode=btn.dataset.sourceMode;
    const hidden=root.querySelector('#project-source-mode'); if(hidden) hidden.value=mode;
    const gitBox=root.querySelector('#project-git-fields'); if(gitBox) gitBox.style.display=mode==='git'?'block':'none';
    const zipBox=root.querySelector('#project-zip-fields'); if(zipBox) zipBox.style.display=mode==='zip'?'block':'none';
    const empBox=root.querySelector('#project-empty-fields'); if(empBox) empBox.style.display=mode==='empty'?'block':'none';
    const urlIn=root.querySelector('#project-url'); if(urlIn) urlIn.required=(mode==='git');
    const zipIn=root.querySelector('#project-zip'); if(zipIn) zipIn.required=(mode==='zip');
    const subBtn=root.querySelector('#project-submit-btn');
    if (subBtn) subBtn.textContent = mode==='git' ? 'Connect & Import' : mode==='zip' ? 'Upload & Create' : 'Create Empty Project';
  }));
  root.querySelectorAll('[data-upload]').forEach(el=>el.addEventListener('change',e=>{const file=e.target.files?.[0];if(file)uploadProject(Number(el.dataset.upload),file,el.dataset.requireConfirm==='true');}));
  root.querySelector('.modal-backdrop')?.addEventListener('click',e=>{if(e.target===e.currentTarget)closeModal();});
  root.querySelector('[data-form="project"]')?.addEventListener('submit',e=>{e.preventDefault();submitProject(e.currentTarget);});
  root.querySelector('[data-form="connect-git"]')?.addEventListener('submit',e=>{e.preventDefault();connectGit(e.currentTarget);});
  root.querySelector('[data-form="requirement"]')?.addEventListener('submit',e=>{e.preventDefault();submitRequirement(e.currentTarget);});
  root.querySelector('[data-form="manual-test"]')?.addEventListener('submit',e=>{e.preventDefault();submitManualTest(e.currentTarget);});
  root.querySelector('[data-form="create-test"]')?.addEventListener('submit',e=>{e.preventDefault();submitCreateTest(e.currentTarget);});
}
function openModal(title,body){modalReturnFocus=document.activeElement;document.querySelector('#modal-root').innerHTML=`<div class="modal-backdrop"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title" tabindex="-1"><header class="modal-head"><h2 id="modal-title" class="panel-title">${esc(title)}</h2><button class="icon-btn" data-action="close-modal" aria-label="${esc(t('close'))}">${icon('close')}</button></header><div class="modal-body">${body}</div></section></div>`;bindModal();document.querySelector('#modal-root input, #modal-root button, #modal-root select, #modal-root textarea')?.focus();document.querySelector('#modal-root .modal')?.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();closeModal();return;}if(e.key!=='Tab')return;const dialog=e.currentTarget;const items=[...dialog.querySelectorAll('a[href],button:not(:disabled),input:not(:disabled),select:not(:disabled),textarea:not(:disabled),[tabindex]:not([tabindex="-1"])')].filter(x=>x.offsetParent!==null);if(!items.length){e.preventDefault();dialog.focus();return;}const first=items[0],last=items[items.length-1];if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}});}
function closeModal(){document.querySelector('#modal-root').innerHTML='';if(modalReturnFocus?.isConnected)modalReturnFocus.focus();modalReturnFocus=null;}

let graphCleanup = null;
let graphController = { resetCamera: ()=>{}, fitGraph: ()=>{}, zoomBy: ()=>{} };

function _nodeRiskMap() {
  const map = new Map();
  const rank = { critical: 4, high: 3, medium: 2, low: 1, info: 0 };
  for (const f of (state.analysis?.findings || [])) {
    const cur = map.get(f.file_path);
    const r = rank[f.severity] ?? 0;
    if (!cur || r > cur.rank) map.set(f.file_path, { severity: f.severity, rank: r });
  }
  return map;
}

function _nodeColorHex(n, riskMap) {
  if (n.type === 'external') return '#a88bff';
  const risk = riskMap.get(n.id);
  if (risk && risk.rank >= 3) return '#ff6b81';
  if ((n.fan_in || 0) >= 4) return '#f4bc71';
  return '#38bdf8';
}

function _compute3DLayout(nodes, edges) {
  const pos = new Map();
  const vel = new Map();
  const N = nodes.length;
  nodes.forEach((n, i) => {
    const phi = Math.acos(1 - (2 * (i + 0.5)) / Math.max(1, N));
    const theta = Math.PI * (1 + Math.sqrt(5)) * i;
    const rad = n.type === 'external' ? 110 : 72;
    pos.set(n.id, {
      x: rad * Math.sin(phi) * Math.cos(theta),
      y: rad * Math.sin(phi) * Math.sin(theta),
      z: rad * Math.cos(phi),
    });
    vel.set(n.id, { x: 0, y: 0, z: 0 });
  });
  const idToNode = new Map(nodes.map(n => [n.id, n]));
  const iters = Math.min(110, Math.max(40, Math.floor(2500 / Math.max(1, N))));
  for (let step = 0; step < iters; step++) {
    // Repulsion
    for (let i = 0; i < N; i++) {
      const a = nodes[i], pa = pos.get(a.id), va = vel.get(a.id);
      for (let j = i + 1; j < N; j++) {
        const b = nodes[j], pb = pos.get(b.id), vb = vel.get(b.id);
        let dx = pa.x - pb.x, dy = pa.y - pb.y, dz = pa.z - pb.z;
        const d2 = dx*dx + dy*dy + dz*dz + 1.0;
        const f = 1400 / d2;
        const inv = Math.sqrt(d2);
        const fx = (dx / inv) * f, fy = (dy / inv) * f, fz = (dz / inv) * f;
        va.x += fx; va.y += fy; va.z += fz;
        vb.x -= fx; vb.y -= fy; vb.z -= fz;
      }
    }
    // Spring attraction on edges
    for (const e of edges) {
      const pa = pos.get(e.source), pb = pos.get(e.target);
      if (!pa || !pb) continue;
      const dx = pb.x - pa.x, dy = pb.y - pa.y, dz = pb.z - pa.z;
      const dist = Math.sqrt(dx*dx + dy*dy + dz*dz) || 1;
      const targetLen = e.kind === 'external' ? 52 : 36;
      const f = (dist - targetLen) * 0.06;
      const fx = (dx / dist) * f, fy = (dy / dist) * f, fz = (dz / dist) * f;
      const va = vel.get(e.source), vb = vel.get(e.target);
      va.x += fx; va.y += fy; va.z += fz;
      vb.x -= fx; vb.y -= fy; vb.z -= fz;
    }
    // Centering + damping
    for (const n of nodes) {
      const p = pos.get(n.id), v = vel.get(n.id);
      v.x = (v.x - p.x * 0.015) * 0.82;
      v.y = (v.y - p.y * 0.015) * 0.82;
      v.z = (v.z - p.z * 0.015) * 0.82;
      p.x += v.x; p.y += v.y; p.z += v.z;
    }
  }
  return pos;
}

function _draw2DFallback(stage, nodes, edges, riskMap, badgeEl) {
  if (badgeEl) badgeEl.textContent = `2D Interactive · ${nodes.length} nodes · ${edges.length} edges`;
  const canvas = document.createElement('canvas');
  canvas.style.width = '100%';
  canvas.style.height = '100%';
  stage.appendChild(canvas);
  const ctx = canvas.getContext('2d');
  const cw = stage.clientWidth || 800, ch = stage.clientHeight || 500;
  canvas.width = cw * devicePixelRatio;
  canvas.height = ch * devicePixelRatio;
  ctx.scale(devicePixelRatio, devicePixelRatio);
  if (!nodes.length) {
    ctx.fillStyle = '#8b9ab2'; ctx.font = '13px DM Sans'; ctx.textAlign = 'center';
    ctx.fillText('No graph nodes match the current filter. Run analysis first.', cw / 2, ch / 2);
    return;
  }
  const layout3d = _compute3DLayout(nodes, edges);
  const pos = new Map();
  let maxCoord = 1;
  layout3d.forEach(p => { maxCoord = Math.max(maxCoord, Math.abs(p.x), Math.abs(p.y)); });
  const scaleBase = Math.min(cw, ch) * 0.38 / maxCoord;
  layout3d.forEach((p, id) => pos.set(id, { x: p.x * scaleBase, y: p.y * scaleBase }));

  let zoom = 1, panX = cw / 2, panY = ch / 2, dragging = false, lx = 0, ly = 0;
  function render2D() {
    ctx.clearRect(0, 0, cw, ch);
    ctx.save();
    ctx.translate(panX, panY);
    ctx.scale(zoom, zoom);
    const selId = state.selectedGraphNode?.id || null;
    const connectedSet = new Set();
    if (selId) {
      connectedSet.add(selId);
      edges.forEach(e => { if (e.source === selId) connectedSet.add(e.target); if (e.target === selId) connectedSet.add(e.source); });
    }
    edges.forEach(e => {
      const a = pos.get(e.source), b = pos.get(e.target);
      if (!a || !b) return;
      const isHi = !selId || e.source === selId || e.target === selId;
      ctx.beginPath();
      ctx.strokeStyle = !isHi ? 'rgba(100,116,139,0.12)' : e.kind === 'external' ? 'rgba(168,139,255,0.55)' : 'rgba(56,189,248,0.68)';
      ctx.lineWidth = (isHi && selId ? 2.0 : 1.2) / zoom;
      ctx.moveTo(a.x, a.y); ctx.lineTo(b.x, b.y); ctx.stroke();
      // Directional arrowhead near target
      const ang = Math.atan2(b.y - a.y, b.x - a.x);
      const ax = b.x - Math.cos(ang) * 9, ay = b.y - Math.sin(ang) * 9;
      const head = 5.5 / Math.sqrt(zoom);
      ctx.beginPath();
      ctx.fillStyle = ctx.strokeStyle;
      ctx.moveTo(ax, ay);
      ctx.lineTo(ax - head * Math.cos(ang - 0.45), ay - head * Math.sin(ang - 0.45));
      ctx.lineTo(ax - head * Math.cos(ang + 0.45), ay - head * Math.sin(ang + 0.45));
      ctx.closePath(); ctx.fill();
    });
    nodes.forEach(n => {
      const p = pos.get(n.id);
      const col = selId === n.id ? '#ffffff' : _nodeColorHex(n, riskMap);
      const dimmed = selId && !connectedSet.has(n.id);
      const r = Math.min(13, 5 + Math.sqrt((n.fan_in || 0) + (n.fan_out || 0)) * 1.5);
      ctx.globalAlpha = dimmed ? 0.22 : 1;
      ctx.beginPath(); ctx.fillStyle = col; ctx.shadowBlur = dimmed ? 0 : 12; ctx.shadowColor = col;
      ctx.arc(p.x, p.y, r, 0, Math.PI * 2); ctx.fill(); ctx.shadowBlur = 0;
      ctx.fillStyle = '#e2e8f0'; ctx.font = `${Math.max(9, 11 / Math.sqrt(zoom))}px DM Mono`;
      ctx.fillText(n.label.slice(0, 22), p.x + r + 4, p.y + 3);
    });
    ctx.globalAlpha = 1;
    ctx.restore();
  }
  render2D();
  canvas.onmousedown = e => { dragging = true; lx = e.clientX; ly = e.clientY; };
  window.addEventListener('mouseup', () => { dragging = false; });
  canvas.onmousemove = e => { if (dragging) { panX += e.clientX - lx; panY += e.clientY - ly; lx = e.clientX; ly = e.clientY; render2D(); } };
  canvas.onwheel = e => { e.preventDefault(); zoom = Math.max(0.3, Math.min(4, zoom * (e.deltaY < 0 ? 1.12 : 0.89))); render2D(); };
  canvas.onclick = e => {
    const rect = canvas.getBoundingClientRect();
    const wx = (e.clientX - rect.left - panX) / zoom, wy = (e.clientY - rect.top - panY) / zoom;
    const hit = nodes.find(n => { const p = pos.get(n.id); return p && Math.hypot(p.x - wx, p.y - wy) < 16 / zoom; });
    if (hit) selectGraphNode(hit);
  };
  graphController = {
    resetCamera: () => { zoom = 1; panX = cw / 2; panY = ch / 2; render2D(); },
    fitGraph: () => { zoom = 0.95; panX = cw / 2; panY = ch / 2; render2D(); },
    zoomBy: (f) => { zoom = Math.max(0.3, Math.min(4, zoom * f)); render2D(); },
  };
}

async function drawGraph() {
  if (graphCleanup) { try { graphCleanup(); } catch {} graphCleanup = null; }
  const stage = document.querySelector('#graph-stage');
  if (!stage) return;
  stage.querySelectorAll('canvas').forEach(c => c.remove());
  const badgeEl = document.querySelector('#graph-engine-badge');
  const tooltip = document.querySelector('#graph-tooltip');

  const allNodes = state.graph?.nodes || [];
  const allEdges = state.graph?.edges || [];
  const nodes = allNodes.filter(n =>
    (state.graphFilter === 'all' || n.type === state.graphFilter) &&
    (!state.graphSearch || n.id.toLowerCase().includes(state.graphSearch.toLowerCase()))
  );
  const visibleIds = new Set(nodes.map(n => n.id));
  const edges = allEdges.filter(e => visibleIds.has(e.source) && visibleIds.has(e.target));
  const riskMap = _nodeRiskMap();

  if (state.graphMode !== '3d' || !nodes.length) {
    _draw2DFallback(stage, nodes, edges, riskMap, badgeEl);
    return;
  }

  try {
    const [THREE, { OrbitControls }] = await Promise.all([
      import('https://cdn.jsdelivr.net/npm/three@0.160.0/+esm'),
      import('https://cdn.jsdelivr.net/npm/three@0.160.0/examples/jsm/controls/OrbitControls.js/+esm'),
    ]);
    if (!document.querySelector('#graph-stage')) return;

    const width = stage.clientWidth || 860, height = stage.clientHeight || 520;
    const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.setSize(width, height);
    stage.appendChild(renderer.domElement);

    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(50, width / height, 0.5, 2000);
    camera.position.set(0, 65, 220);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.07;
    controls.minDistance = 35;
    controls.maxDistance = 650;

    scene.add(new THREE.AmbientLight(0xdbeafe, 0.85));
    const keyLight = new THREE.PointLight(0x6de5ed, 2.2, 700);
    keyLight.position.set(120, 160, 140);
    scene.add(keyLight);
    const rimLight = new THREE.PointLight(0xa88bff, 1.8, 700);
    rimLight.position.set(-140, -90, -120);
    scene.add(rimLight);

    const grid = new THREE.GridHelper(320, 24, 0x1e3a5f, 0x112038);
    grid.position.y = -115;
    grid.material.opacity = 0.35;
    grid.material.transparent = true;
    scene.add(grid);

    const pos = _compute3DLayout(nodes, edges);
    const nodeMeshes = [];
    const meshById = new Map();

    const selId = state.selectedGraphNode?.id || null;
    const connectedSet = new Set();
    if (selId) {
      connectedSet.add(selId);
      edges.forEach(e => { if (e.source === selId) connectedSet.add(e.target); if (e.target === selId) connectedSet.add(e.source); });
    }

    // Edges + directional cones
    const intPos = [], extPos = [], dimPos = [];
    const coneGeom = new THREE.ConeGeometry(1.5, 4.5, 8);
    const arrowMatInt = new THREE.MeshBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: 0.78 });
    const arrowMatExt = new THREE.MeshBasicMaterial({ color: 0xa88bff, transparent: true, opacity: 0.5 });
    edges.forEach(e => {
      const a = pos.get(e.source), b = pos.get(e.target);
      if (!a || !b) return;
      const isHi = !selId || e.source === selId || e.target === selId;
      if (!isHi) {
        dimPos.push(a.x, a.y, a.z, b.x, b.y, b.z);
        return;
      }
      const targetArr = e.kind === 'external' ? extPos : intPos;
      targetArr.push(a.x, a.y, a.z, b.x, b.y, b.z);
      const va = new THREE.Vector3(a.x, a.y, a.z), vb = new THREE.Vector3(b.x, b.y, b.z);
      const dir = new THREE.Vector3().subVectors(vb, va);
      const len = dir.length();
      if (len > 10) {
        dir.normalize();
        const cone = new THREE.Mesh(coneGeom, e.kind === 'external' ? arrowMatExt : arrowMatInt);
        cone.position.copy(vb).addScaledVector(dir, -7.5);
        cone.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
        scene.add(cone);
      }
    });
    if (dimPos.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(dimPos, 3));
      scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x475569, transparent: true, opacity: 0.1 })));
    }
    if (intPos.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(intPos, 3));
      scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0x38bdf8, transparent: true, opacity: selId ? 0.85 : 0.45 })));
    }
    if (extPos.length) {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(extPos, 3));
      scene.add(new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: 0xa88bff, transparent: true, opacity: selId ? 0.65 : 0.26 })));
    }

    function makeLabelSprite(text, color) {
      const c = document.createElement('canvas');
      c.width = 256; c.height = 48;
      const cx = c.getContext('2d');
      cx.font = '600 20px DM Mono, monospace';
      cx.textAlign = 'center';
      cx.fillStyle = 'rgba(8,13,27,0.72)';
      cx.fillRect(14, 6, 228, 34);
      cx.fillStyle = color;
      cx.fillText(text.slice(0, 20), 128, 30);
      const tex = new THREE.CanvasTexture(c);
      const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
      sp.scale.set(28, 5.2, 1);
      return sp;
    }

    nodes.forEach(n => {
      const p = pos.get(n.id);
      const colHex = _nodeColorHex(n, riskMap);
      const isSelected = state.selectedGraphNode?.id === n.id;
      const deg = (n.fan_in || 0) + (n.fan_out || 0);
      const radius = Math.min(8.5, 3.0 + Math.sqrt(deg) * 1.1);
      const geom = n.type === 'external' ? new THREE.OctahedronGeometry(radius, 0) : new THREE.SphereGeometry(radius, 22, 22);
      const mat = new THREE.MeshStandardMaterial({
        color: isSelected ? 0xffffff : colHex,
        emissive: isSelected ? 0x6de5ed : colHex,
        emissiveIntensity: isSelected ? 0.85 : 0.38,
        roughness: 0.28,
        metalness: 0.25,
      });
      const mesh = new THREE.Mesh(geom, mat);
      mesh.position.set(p.x, p.y, p.z);
      mesh.userData = { node: n, baseColor: colHex };
      scene.add(mesh);
      nodeMeshes.push(mesh);
      meshById.set(n.id, mesh);

      if (nodes.length <= 36 || deg >= 2 || isSelected) {
        const label = makeLabelSprite(n.label, isSelected ? '#ffffff' : '#cbd5e1');
        label.position.set(p.x, p.y + radius + 5.5, p.z);
        scene.add(label);
      }
    });

    const raycaster = new THREE.Raycaster();
    const pointer = new THREE.Vector2();
    let hovered = null;
    let downPos = { x: 0, y: 0 };

    const onPointerMove = (ev) => {
      const rect = renderer.domElement.getBoundingClientRect();
      pointer.x = ((ev.clientX - rect.left) / rect.width) * 2 - 1;
      pointer.y = -((ev.clientY - rect.top) / rect.height) * 2 + 1;
      raycaster.setFromCamera(pointer, camera);
      const hits = raycaster.intersectObjects(nodeMeshes, false);
      if (hits.length) {
        const hitMesh = hits[0].object;
        const n = hitMesh.userData.node;
        hovered = hitMesh;
        renderer.domElement.style.cursor = 'pointer';
        if (tooltip) {
          tooltip.style.display = 'block';
          tooltip.style.left = `${Math.min(rect.width - 220, ev.clientX - rect.left + 12)}px`;
          tooltip.style.top = `${Math.max(10, ev.clientY - rect.top - 14)}px`;
          tooltip.innerHTML = `<strong>${esc(n.id)}</strong><br/><span class="muted">in: ${n.fan_in||0} · out: ${n.fan_out||0} · ${esc(n.language||n.type)}</span>`;
        }
      } else {
        hovered = null;
        renderer.domElement.style.cursor = 'grab';
        if (tooltip) tooltip.style.display = 'none';
      }
    };
    const onPointerDown = (ev) => { downPos = { x: ev.clientX, y: ev.clientY }; };
    const onClick = (ev) => {
      if (Math.hypot(ev.clientX - downPos.x, ev.clientY - downPos.y) > 6) return;
      if (hovered?.userData?.node) selectGraphNode(hovered.userData.node);
    };
    renderer.domElement.addEventListener('pointermove', onPointerMove);
    renderer.domElement.addEventListener('pointerdown', onPointerDown);
    renderer.domElement.addEventListener('click', onClick);

    const fitGraph = () => {
      camera.position.set(0, 65, Math.max(160, Math.min(340, nodes.length * 6)));
      controls.target.set(0, 0, 0);
      controls.update();
    };
    graphController = {
      resetCamera: () => { camera.position.set(0, 65, 220); controls.target.set(0, 0, 0); controls.update(); },
      fitGraph,
      zoomBy: (f) => { camera.position.multiplyScalar(1 / f); controls.update(); },
    };
    if (badgeEl) badgeEl.textContent = `3D WebGL · ${nodes.length} nodes · ${edges.length} edges`;

    let rafId = 0;
    const animate = () => {
      rafId = requestAnimationFrame(animate);
      controls.update();
      renderer.render(scene, camera);
    };
    animate();

    graphCleanup = () => {
      cancelAnimationFrame(rafId);
      renderer.domElement.removeEventListener('pointermove', onPointerMove);
      renderer.domElement.removeEventListener('pointerdown', onPointerDown);
      renderer.domElement.removeEventListener('click', onClick);
      controls.dispose();
      renderer.dispose();
    };
  } catch {
    _draw2DFallback(stage, nodes, edges, riskMap, badgeEl);
  }
}

async function selectGraphNode(node){
  state.selectedGraphNode = node;
  const picker = document.querySelector('#graph-node');
  if (picker) picker.value = node.id;
  if (path() === '/app/graph') drawGraph();
  const detail=document.querySelector('#graph-detail');
  if(!detail)return;
  detail.innerHTML=loadingView();
  const edges = state.graph?.edges || [];
  const directDeps = edges.filter(e => e.source === node.id);
  const directImporters = edges.filter(e => e.target === node.id);
  try{
    const r = node.type === 'external'
      ? { affected: directImporters.map(e => ({ path: e.source, depth: 1 })), note: 'Files directly importing this external package.' }
      : await api.get(`/projects/${state.projectId}/impact?path=${encodeURIComponent(node.id)}`);
    const affectedList = (r.affected || []).map(x => typeof x === 'string' ? { path: x, depth: 1 } : x);
    detail.innerHTML=`
      <div class="panel-kicker">${esc(t('selectedNode'))} · ${esc(node.language || node.type)}</div>
      <h2 class="panel-title" style="margin:10px 0;word-break:break-word">${esc(node.id)}</h2>
      <p class="tiny muted">${esc(r.note||'')}</p>
      <div class="score"><span>Fan-in (incoming)</span><strong>${node.fan_in||0}</strong></div>
      <div class="score"><span>Fan-out (outgoing)</span><strong>${node.fan_out||0}</strong></div>
      <div class="score"><span>Lines</span><strong>${node.lines||'—'}</strong></div>
      <h3 class="panel-title" style="margin-top:16px">Outgoing dependencies (${directDeps.length})</h3>
      <div style="max-height:110px;overflow:auto;margin-top:6px">${directDeps.map(e=>`<p class="tiny mono" style="margin:3px 0"><span class="badge info" style="padding:1px 5px;font-size:9px">${esc(e.rel||e.kind)}</span> ${esc(e.target)}</p>`).join('')||'<p class="tiny muted">None</p>'}</div>
      <h3 class="panel-title" style="margin-top:16px">Incoming importers (${directImporters.length})</h3>
      <div style="max-height:110px;overflow:auto;margin-top:6px">${directImporters.map(e=>`<p class="tiny mono" style="margin:3px 0"><span class="badge medium" style="padding:1px 5px;font-size:9px">${esc(e.rel||e.kind)}</span> ${esc(e.source)}</p>`).join('')||'<p class="tiny muted">None</p>'}</div>
      <h3 class="panel-title" style="margin-top:16px">${esc(t('affectedFiles'))} (${affectedList.length})</h3>
      <div style="max-height:140px;overflow:auto;margin-top:6px">${affectedList.map(x=>`<p class="tiny mono" style="margin:3px 0">d${x.depth} · ${esc(x.path)}</p>`).join('')||`<p class="tiny muted">${esc(t('noImpact'))}</p>`}</div>`;
  }catch(e){detail.innerHTML=errorView(e.message);}
}

function bind(){
  // Dynamic model updater on provider select
  document.querySelector('#provider')?.addEventListener('change', (e) => {
    const prov = e.target.value;
    const modelSel = document.querySelector('#model');
    const models = state.ai?.provider_models || {
      openai: [
        { id: 'gemini-3.5-flash-lite', name: 'Google Gemini 3.5 Flash-Lite (Verified · Fast & Free)' },
        { id: 'gemini-3.5-flash', name: 'Google Gemini 3.5 Flash (Verified · Balanced)' }
      ],
      local: [
        { id: 'ml-engine-v1', name: 'Local AI Engine v1 (TF-IDF + PageRank + Monte Carlo · Offline)' }
      ]
    };
    if (modelSel && models[prov]) {
      modelSel.innerHTML = models[prov].map(m => `<option value="${m.id}">${esc(m.name)}</option>`).join('');
    }
  });

  document.querySelectorAll('[data-lang]').forEach((el)=>el.addEventListener('change',(e)=>setLang(e.target.value)));
  document.querySelector('[data-project]')?.addEventListener('change',(e)=>{state.projectId=Number(e.target.value);sessionStorage.setItem('oracle.project',String(state.projectId));_resetProjectViewState();navigate('/app');});
  document.querySelectorAll('a[href^="/"]').forEach((a)=>a.addEventListener('click',(e)=>{const href=a.getAttribute('href');if(href?.startsWith('/')&&!href.startsWith('//')){e.preventDefault();navigate(href);}}));
  document.querySelectorAll('[data-action]').forEach((el)=>el.addEventListener('click',async(e)=>{
    const action=el.dataset.action;
    if(action==='toggle-nav')document.querySelector('#sidebar')?.classList.toggle('open');
    if(action==='signout'){if(confirm(t('signoutConfirm'))){setToken(null);state.user=null;state.authUnavailable=false;sessionStorage.removeItem('oracle.project');navigate('/signed-out');}}
    if(action==='run-analysis')runAnalysis();
    if(action==='new-project')createProject();
    if(action==='delete-project')deleteProject(Number(el.dataset.id));
    if(action==='browse-files')browseFiles(Number(el.dataset.id));
    if(action==='sync-project')syncProjectNow(Number(el.dataset.id));
    if(action==='connect-git')openGitModal(Number(el.dataset.id));
    if(action==='change-source'||action==='update-source')openUpdateSourceModal(Number(el.dataset.id));
    if(action==='download-project')downloadProject(Number(el.dataset.id),el.dataset.name||'project');
    if(action==='select-project'){state.projectId=Number(el.dataset.id);sessionStorage.setItem('oracle.project',String(state.projectId));_resetProjectViewState();navigate('/app');}
    if(action==='generate-fix')generateFix(Number(el.dataset.job),Number(el.dataset.index));
    if(action==='apply-fix')applyFix();
    if(action==='close-modal')closeModal();
    if(action==='modal-backdrop'&&e.target===el)closeModal();
    if(action==='new-requirement')newRequirement();
    if(action==='add-test')addManualTest(Number(el.dataset.id));
    if(action==='suggest-tests')suggestTests(Number(el.dataset.id));
    if(action==='review-test')reviewTest(Number(el.dataset.id),el.dataset.status);
    if(action==='delete-test-case')deleteTestCase(Number(el.dataset.id));
    if(action==='delete-scenario')deleteScenario(el.dataset.id);
    if(action==='create-test')createTest();
    if(action==='generate-test-plan')generateTestPlan();
    if(action==='case-decision')updateCaseDecision(Number(el.dataset.plan),Number(el.dataset.id),el.dataset.status);
    if(action==='bulk-plan-decision')bulkPlanDecision(Number(el.dataset.plan),el.dataset.status);
    if(action==='approve-test')approveTest(Number(el.dataset.id));
    if(action==='cancel-test')cancelTest(Number(el.dataset.id));
    if(action==='retry-diagnostics')retryDiagnostics();
    if(action==='repair-sandbox')repairSandbox();
    if(action==='improvements')improvements();
    if(action==='refresh-improvements')render();
    if(action==='filter-improvements'){state.improvementsFilter=el.dataset.status||'all';render();}
    if(action==='imp-status')updateImprovementStatus(Number(el.dataset.id),el.dataset.status);
    if(action==='test-ai')testAI();
    if(action==='load-tests'){api.clearCache();render({background:true});}
    if(action==='load-graph'){state.graph=await safeLoad(()=>api.get(`/projects/${state.projectId}/graph`));render();}
    if(action==='toggle-graph-mode'){state.graphMode=state.graphMode==='3d'?'2d':'3d';render();}
    if(action==='graph-zoom-in')graphController.zoomBy(1.25);
    if(action==='graph-zoom-out')graphController.zoomBy(0.8);
    if(action==='graph-fit')graphController.fitGraph();
    if(action==='graph-reset')graphController.resetCamera();
    if(action==='refresh-dashboard'){api.clearCache();render();}
    if(action==='reload'){if(getToken()&&!state.user)await loadUser();render();}
    if(action==='revert-fix'){if(confirm('Restore the original file?')){try{await api.post(`/projects/${state.projectId}/fixes/${el.dataset.id}/revert`);toast('Fix reverted');render();}catch(err){toast(err.message,'error');}}}
  }));
  document.querySelector('#graph-search')?.addEventListener('input',(e)=>{state.graphSearch=e.target.value;drawGraph();});
  document.querySelector('#graph-filter')?.addEventListener('change',(e)=>{state.graphFilter=e.target.value;drawGraph();});
  document.querySelector('#chart-sev-filter')?.addEventListener('change',(e)=>{state.chartSeverity=e.target.value;render();});
  document.querySelector('#chart-cat-filter')?.addEventListener('change',(e)=>{state.chartCategory=e.target.value;render();});
  document.querySelectorAll('[data-chart-nav]').forEach((el)=>el.addEventListener('click',()=>{
    const navType=el.dataset.chartNav, val=el.dataset.val;
    if(navType==='file'){state.search=val;state.filter='all';navigate('/app/analysis');}
    else if(navType==='graph'){state.selectedGraphNode=state.graph?.nodes?.find(n=>n.id===val)||null;navigate('/app/graph');}
    else if(navType==='category'){state.search='';state.filter='all';navigate('/app/analysis');}
  }));
  document.querySelectorAll('[data-upload]').forEach((el)=>el.addEventListener('change',(e)=>{const file=e.target.files?.[0];if(file)uploadProject(Number(el.dataset.upload),file);}));
  document.querySelector('[data-graph-node]')?.addEventListener('change',(e)=>{const node=state.graph?.nodes?.find(n=>String(n.id)===e.target.value);if(node)selectGraphNode(node);});
  document.querySelector('[data-auto-rescan]')?.addEventListener('change',(e)=>localStorage.setItem('oracle.autoRescan',String(e.target.checked)));
  document.querySelector('[data-form="auth"]')?.addEventListener('submit',(e)=>{e.preventDefault();onAuth(e.currentTarget);});
  document.querySelector('[data-form="scenario"]')?.addEventListener('submit',(e)=>{e.preventDefault();createScenario(e.currentTarget);});
  document.querySelector('[data-form="settings"]')?.addEventListener('submit',(e)=>{e.preventDefault();saveSettings(e.currentTarget);});
  document.querySelector('[data-form="project"]')?.addEventListener('submit',(e)=>{e.preventDefault();submitProject(e.currentTarget);});
  document.querySelector('[data-form="requirement"]')?.addEventListener('submit',(e)=>{e.preventDefault();submitRequirement(e.currentTarget);});
  document.querySelector('[data-form="manual-test"]')?.addEventListener('submit',(e)=>{e.preventDefault();submitManualTest(e.currentTarget);});
  document.querySelector('[data-form="create-test"]')?.addEventListener('submit',(e)=>{e.preventDefault();submitCreateTest(e.currentTarget);});
  document.querySelectorAll('[data-form="link-test"]').forEach((f)=>f.addEventListener('submit',(e)=>{e.preventDefault();submitLinkTest(e.currentTarget);}));
  const updateFindingList=()=>{const box=document.querySelector('#findings-list');if(!box||!state.analysis)return;const all=state.analysis.findings||[];const filtered=all.filter(f=>(state.filter==='all'||f.severity===state.filter)&&(!state.search||`${f.title} ${f.file_path}`.toLowerCase().includes(state.search.toLowerCase())));box.innerHTML=filtered.length?filtered.map((f,i)=>renderFinding(f,state.analysis,i)).join(''):emptyView('No findings match this filter');const count=document.querySelector('#finding-count');if(count)count.textContent=`${filtered.length} / ${all.length}`;box.querySelectorAll('[data-action="generate-fix"]').forEach(el=>el.addEventListener('click',()=>generateFix(Number(el.dataset.job),Number(el.dataset.index))));};
  let _searchTimer = null;
  document.querySelector('[data-filter]')?.addEventListener('change',(e)=>{state.filter=e.target.value;updateFindingList();});
  document.querySelector('[data-search]')?.addEventListener('input',(e)=>{state.search=e.target.value;clearTimeout(_searchTimer);_searchTimer=setTimeout(updateFindingList, 150);});
  document.querySelector('[data-select-test-plan]')?.addEventListener('change',(e)=>{state.activeTestPlanId=Number(e.target.value);render();});
  document.querySelector('[data-plan-filter]')?.addEventListener('change',(e)=>{state.planCaseFilter=e.target.value;render();});
  document.querySelector('[data-plan-search]')?.addEventListener('input',(e)=>{state.planCaseSearch=e.target.value;const pos=e.target.selectionStart;clearTimeout(_searchTimer);_searchTimer=setTimeout(()=>render().then(()=>{const inp=document.querySelector('[data-plan-search]');if(inp){inp.focus();if(pos!=null)inp.setSelectionRange(pos,pos);}}), 150);});
  document.querySelectorAll('[data-chart]').forEach((el)=>el.addEventListener('click',()=>{state.chartType=el.dataset.chart;render();}));
}

window.addEventListener('popstate',render); window.addEventListener('resize',()=>{if(path()==='/app/graph')drawGraph();});
document.documentElement.lang=state.lang;document.documentElement.dir=state.lang==='ar'?'rtl':'ltr';document.body.classList.toggle('rtl',state.lang==='ar');
loadUser().then(()=>render());


/* ==================== HYPER-REALISTIC COSMIC SPACE ENGINE ==================== */
function initCosmicEngine() {
  const canvas = document.querySelector('#cosmic-canvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');
  let width = (canvas.width = window.innerWidth);
  let height = (canvas.height = window.innerHeight);

  window.addEventListener('resize', () => {
    width = canvas.width = window.innerWidth;
    height = canvas.height = window.innerHeight;
  });

  const stars = [];
  const starColors = ['#e0f2fe', '#bae6fd', '#7dd3fc', '#c084fc', '#fef08a', '#ffffff'];
  for (let i = 0; i < 280; i++) {
    stars.push({
      x: (Math.random() - 0.5) * width * 1.6,
      y: (Math.random() - 0.5) * height * 1.6,
      z: Math.random() * 1000 + 1,
      size: Math.random() * 1.8 + 0.6,
      color: starColors[Math.floor(Math.random() * starColors.length)],
      twinkleSpeed: Math.random() * 0.03 + 0.01,
      twinklePhase: Math.random() * Math.PI * 2,
    });
  }

  let meteor = null;
  function spawnMeteor() {
    meteor = {
      x: Math.random() * width * 0.8 + width * 0.1,
      y: Math.random() * (height * 0.3),
      length: Math.random() * 90 + 70,
      speed: Math.random() * 10 + 14,
      angle: Math.PI / 4 + (Math.random() - 0.5) * 0.25,
      alpha: 1,
      decay: Math.random() * 0.02 + 0.015,
    };
  }

  setInterval(() => {
    if (!meteor && Math.random() > 0.2) spawnMeteor();
  }, 4000);

  let mouseX = width / 2;
  let mouseY = height / 2;
  let targetMouseX = mouseX;
  let targetMouseY = mouseY;

  window.addEventListener('mousemove', (e) => {
    targetMouseX = e.clientX;
    targetMouseY = e.clientY;

    const glow = document.querySelector('#cursor-glow');
    if (glow) {
      glow.style.left = `${e.clientX}px`;
      glow.style.top = `${e.clientY}px`;
    }

    const hoveredCard = e.target.closest('.panel, .stat-card, .feature-card, .scenario-card');
    if (hoveredCard) {
      const rect = hoveredCard.getBoundingClientRect();
      hoveredCard.style.setProperty('--mouse-card-x', `${e.clientX - rect.left}px`);
      hoveredCard.style.setProperty('--mouse-card-y', `${e.clientY - rect.top}px`);
    }
  });

  function renderCosmic(time) {
    ctx.clearRect(0, 0, width, height);

    mouseX += (targetMouseX - mouseX) * 0.05;
    mouseY += (targetMouseY - mouseY) * 0.05;
    const offsetX = (mouseX - width / 2) * 0.08;
    const offsetY = (mouseY - height / 2) * 0.08;

    // Nebula 1: Cyan/Sapphire
    const g1 = ctx.createRadialGradient(width * 0.25 - offsetX * 0.3, height * 0.35 - offsetY * 0.3, 20, width * 0.25, height * 0.35, width * 0.55);
    g1.addColorStop(0, 'rgba(14, 165, 233, 0.07)');
    g1.addColorStop(0.5, 'rgba(99, 102, 241, 0.035)');
    g1.addColorStop(1, 'transparent');
    ctx.fillStyle = g1;
    ctx.fillRect(0, 0, width, height);

    // Nebula 2: Violet/Magenta
    const g2 = ctx.createRadialGradient(width * 0.75 + offsetX * 0.2, height * 0.65 + offsetY * 0.2, 30, width * 0.75, height * 0.65, width * 0.5);
    g2.addColorStop(0, 'rgba(168, 85, 247, 0.06)');
    g2.addColorStop(0.6, 'rgba(236, 72, 153, 0.025)');
    g2.addColorStop(1, 'transparent');
    ctx.fillStyle = g2;
    ctx.fillRect(0, 0, width, height);

    // Draw 3D Parallax Stars
    const cx = width / 2;
    const cy = height / 2;

    for (let i = 0; i < stars.length; i++) {
      const star = stars[i];
      star.z -= 0.4;
      if (star.z <= 1) star.z = 1000;

      const k = 460 / star.z;
      const px = star.x * k + cx - offsetX * (1000 - star.z) * 0.001;
      const py = star.y * k + cy - offsetY * (1000 - star.z) * 0.001;

      if (px >= 0 && px <= width && py >= 0 && py <= height) {
        const sz = Math.max(0.4, star.size * k * 0.65);
        const alpha = Math.min(1, Math.max(0.2, (1 - star.z / 1000) * (0.6 + 0.4 * Math.sin(time * star.twinkleSpeed + star.twinklePhase))));

        ctx.fillStyle = star.color;
        ctx.globalAlpha = alpha;
        ctx.beginPath();
        ctx.arc(px, py, sz, 0, Math.PI * 2);
        ctx.fill();

        if (sz > 1.3) {
          ctx.beginPath();
          ctx.arc(px, py, sz * 2.8, 0, Math.PI * 2);
          ctx.fillStyle = star.color;
          ctx.globalAlpha = alpha * 0.25;
          ctx.fill();
        }
      }
    }

    // Draw Shooting Star
    if (meteor) {
      meteor.x += Math.cos(meteor.angle) * meteor.speed;
      meteor.y += Math.sin(meteor.angle) * meteor.speed;
      meteor.alpha -= meteor.decay;

      if (meteor.alpha > 0) {
        const tailX = meteor.x - Math.cos(meteor.angle) * meteor.length;
        const tailY = meteor.y - Math.sin(meteor.angle) * meteor.length;

        const mGrad = ctx.createLinearGradient(tailX, tailY, meteor.x, meteor.y);
        mGrad.addColorStop(0, 'rgba(109, 229, 237, 0)');
        mGrad.addColorStop(0.7, `rgba(168, 139, 255, ${meteor.alpha * 0.6})`);
        mGrad.addColorStop(1, `rgba(255, 255, 255, ${meteor.alpha})`);

        ctx.strokeStyle = mGrad;
        ctx.lineWidth = 2.2;
        ctx.beginPath();
        ctx.moveTo(tailX, tailY);
        ctx.lineTo(meteor.x, meteor.y);
        ctx.stroke();

        ctx.beginPath();
        ctx.arc(meteor.x, meteor.y, 2.5, 0, Math.PI * 2);
        ctx.fillStyle = `rgba(255, 255, 255, ${meteor.alpha})`;
        ctx.fill();
      } else {
        meteor = null;
      }
    }

    ctx.globalAlpha = 1;
    requestAnimationFrame(renderCosmic);
  }

  requestAnimationFrame(renderCosmic);
}

initCosmicEngine();
