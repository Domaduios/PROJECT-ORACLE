import { api, ApiError, getToken, setToken, safeApiBase } from './api.js';

const LANGS = { en: 'English', ar: 'العربية', fr: 'Français', es: 'Español' };
const STRINGS = {
  en: { dashboard:'Dashboard', analysis:'Analysis', improvements:'Improvements', history:'Fix history', charts:'Charts', graph:'Dependency graph', scenarios:'Scenarios', tests:'Test runs', requirements:'Requirements', projects:'Projects', settings:'Settings', signout:'Sign out', signIn:'Sign in', signUp:'Create account', openConsole:'Open console', startFree:'Start free', mission:'MISSION CONTROL / CODE INTELLIGENCE', heroTitle:'See the next move before you change your code.', heroBody:'PROJECT ORACLE maps the architecture, finds risk, and turns a proposed change into clear implementation paths.', enter:'Enter mission control', explore:'Explore the signal', files:'Files', lines:'Lines', problems:'Problems', health:'Project health', runAnalysis:'Run analysis', noProject:'Select a project to begin', noAnalysis:'No analysis yet', createProject:'Create project', upload:'Upload ZIP', importGit:'Import from Git', newRequirement:'New requirement', suggest:'Suggest tests', runTests:'Run tests', save:'Save', cancel:'Cancel', loading:'Loading…', retry:'Try again', empty:'Nothing here yet', noRepo:'Add a repository before running analysis.', live:'Live API', demo:'Demo', liveAI:'Live AI', refresh:'Refresh', delete:'Delete', apply:'Apply fix', preview:'Preview fix', approve:'Approve', reject:'Reject', filter:'Filter', all:'All', title:'Title', description:'Description', priority:'Priority', language:'Language', provider:'Provider', model:'Model', connected:'Connected', unavailable:'Unavailable', signoutConfirm:'Sign out of this session?', back:'Back', create:'Create', details:'Details', close:'Close',menu:'Navigation',active:'ACTIVE',missionOverview:'Mission overview',priorityFindings:'Priority findings',telemetry:'TELEMETRY',trajectory:'Analysis trajectory',requirementsTrace:'Requirements traceability',recentRuns:'Recent test runs',newProject:'New project',noFindings:'No findings match this filter',priorityEngine:'PRIORITY ENGINE / AI',getSuggestions:'Get suggestions',decisionLab:'DECISION LAB / AI',changeDescription:'Change description',suggestApproaches:'Suggest approaches',noScenarios:'No scenarios generated',verification:'VERIFICATION / SANDBOX',detectedFrameworks:'DETECTED FRAMEWORKS',sandboxStatus:'SANDBOX STATUS',runHistory:'Run history',selectNode:'Select a node',selectedNode:'SELECTED NODE',affectedFiles:'Affected files',severityDistribution:'Severity distribution',languageCoverage:'Language coverage',findingsOverTime:'Findings over time',changeLog:'CHANGE LOG / FIXES',allSessionFixes:'All session fixes',modelConfiguration:'MODEL CONFIGURATION',providerSignal:'Provider signal',testConnection:'Test connection',connection:'Connected',testCase:'test cases',approvedTests:'approved tests',priorityHigh:'Priority',noImpact:'No affected files',repositoryFiles:'Repository files',browseFiles:'Browse files',linkedTest:'Linked test ID',execution:'Latest execution',offline:'Server not available' },
  ar: { dashboard:'لوحة التحكم', analysis:'التحليل', improvements:'التحسينات', history:'سجل الإصلاحات', charts:'الرسوم', graph:'خريطة الاعتماديات', scenarios:'السيناريوهات', tests:'تشغيل الاختبارات', requirements:'المتطلبات', projects:'المشروعات', settings:'الإعدادات', signout:'تسجيل الخروج', signIn:'تسجيل الدخول', signUp:'إنشاء حساب', openConsole:'فتح وحدة التحكم', startFree:'ابدأ مجانًا', mission:'مركز القيادة / ذكاء الكود', heroTitle:'اعرف الخطوة التالية قبل أن تغيّر الكود.', heroBody:'يقوم ORACLE برسم بنية مشروعك، واكتشاف المخاطر، وتحويل التغيير المقترح إلى مسارات تنفيذ واضحة.', enter:'دخول مركز القيادة', explore:'استكشف الإشارة', files:'الملفات', lines:'الأسطر', problems:'المشكلات', health:'صحة المشروع', runAnalysis:'تشغيل التحليل', noProject:'اختر مشروعًا للبدء', noAnalysis:'لا يوجد تحليل بعد', createProject:'إنشاء مشروع', upload:'رفع ZIP', importGit:'استيراد من Git', newRequirement:'متطلب جديد', suggest:'اقتراح اختبارات', runTests:'تشغيل الاختبارات', save:'حفظ', cancel:'إلغاء', loading:'جارٍ التحميل…', retry:'حاول مرة أخرى', empty:'لا توجد بيانات بعد', noRepo:'أضف مستودعًا قبل تشغيل التحليل.', live:'واجهة حقيقية', demo:'تجريبي', liveAI:'ذكاء حي', refresh:'تحديث', delete:'حذف', apply:'تطبيق الإصلاح', preview:'معاينة الإصلاح', approve:'اعتماد', reject:'رفض', filter:'تصفية', all:'الكل', title:'العنوان', description:'الوصف', priority:'الأولوية', language:'اللغة', provider:'المزود', model:'النموذج', connected:'متصل', unavailable:'غير متاح', signoutConfirm:'هل تريد تسجيل الخروج؟', back:'رجوع', create:'إنشاء', details:'التفاصيل', close:'إغلاق',menu:'التنقل',active:'نشط',missionOverview:'نظرة عامة على المهمة',priorityFindings:'الملاحظات ذات الأولوية',telemetry:'القياسات',trajectory:'مسار التحليل',requirementsTrace:'تتبّع المتطلبات',recentRuns:'أحدث الاختبارات',newProject:'مشروع جديد',noFindings:'لا توجد ملاحظات تطابق التصفية',priorityEngine:'محرك الأولويات / الذكاء الاصطناعي',getSuggestions:'الحصول على اقتراحات',decisionLab:'مختبر القرار / الذكاء الاصطناعي',changeDescription:'وصف التغيير',suggestApproaches:'اقتراح مسارات',noScenarios:'لم تُنشأ سيناريوهات بعد',verification:'التحقق / البيئة المعزولة',detectedFrameworks:'أطر الاختبار المكتشفة',sandboxStatus:'حالة البيئة المعزولة',runHistory:'سجل التشغيل',selectNode:'اختر عقدة',selectedNode:'العقدة المحددة',affectedFiles:'الملفات المتأثرة',severityDistribution:'توزيع الخطورة',languageCoverage:'تغطية اللغات',findingsOverTime:'الملاحظات عبر الزمن',changeLog:'سجل التغييرات / الإصلاحات',allSessionFixes:'إصلاحات الجلسة',modelConfiguration:'إعداد النموذج',providerSignal:'حالة المزود',testConnection:'اختبار الاتصال',connection:'متصل',testCase:'حالة اختبار',approvedTests:'اختبارات معتمدة',priorityHigh:'الأولوية',noImpact:'لا توجد ملفات متأثرة',repositoryFiles:'ملفات المستودع',browseFiles:'استعراض الملفات',linkedTest:'معرّف الاختبار المرتبط',execution:'أحدث تنفيذ',offline:'الخادم غير متاح' },
  fr: { dashboard:'Tableau de bord', analysis:'Analyse', improvements:'Améliorations', history:'Historique', charts:'Graphiques', graph:'Graphe des dépendances', scenarios:'Scénarios', tests:'Tests', requirements:'Exigences', projects:'Projets', settings:'Paramètres', signout:'Déconnexion', signIn:'Connexion', signUp:'Créer un compte', openConsole:'Ouvrir la console', startFree:'Commencer', heroTitle:'Voyez le prochain mouvement avant de modifier votre code.', heroBody:'ORACLE cartographie l’architecture, détecte les risques et transforme un changement en options claires.', enter:'Entrer dans la console', explore:'Explorer le signal', files:'Fichiers', lines:'Lignes', problems:'Problèmes', health:'Santé du projet', runAnalysis:'Lancer l’analyse', noProject:'Sélectionnez un projet', noAnalysis:'Aucune analyse', createProject:'Créer un projet', upload:'Importer ZIP', importGit:'Importer Git', newRequirement:'Nouvelle exigence', suggest:'Suggérer des tests', runTests:'Lancer les tests', save:'Enregistrer', cancel:'Annuler', loading:'Chargement…', retry:'Réessayer', empty:'Rien ici', noRepo:'Ajoutez un dépôt avant l’analyse.', live:'API réelle', demo:'Démo', liveAI:'IA active', refresh:'Actualiser', delete:'Supprimer', apply:'Appliquer', preview:'Prévisualiser', approve:'Approuver', reject:'Rejeter', filter:'Filtrer', all:'Tous', title:'Titre', description:'Description', priority:'Priorité', language:'Langue', provider:'Fournisseur', model:'Modèle', connected:'Connecté', unavailable:'Indisponible', signoutConfirm:'Se déconnecter ?', back:'Retour', create:'Créer', details:'Détails', close:'Fermer',menu:'Navigation',active:'ACTIF',missionOverview:'Vue de mission',priorityFindings:'Constats prioritaires',telemetry:'TÉLÉMÉTRIE',trajectory:'Historique d’analyse',requirementsTrace:'Traçabilité des exigences',recentRuns:'Tests récents',newProject:'Nouveau projet',noFindings:'Aucun constat correspondant',priorityEngine:'MOTEUR DE PRIORITÉ / IA',getSuggestions:'Obtenir des suggestions',decisionLab:'LABORATOIRE DE DÉCISION / IA',changeDescription:'Description du changement',suggestApproaches:'Suggérer des approches',noScenarios:'Aucun scénario généré',verification:'VÉRIFICATION / SANDBOX',detectedFrameworks:'CADRES DÉTECTÉS',sandboxStatus:'ÉTAT DU SANDBOX',runHistory:'Historique des exécutions',selectNode:'Sélectionnez un nœud',selectedNode:'NŒUD SÉLECTIONNÉ',affectedFiles:'Fichiers affectés',severityDistribution:'Répartition des sévérités',languageCoverage:'Couverture des langages',findingsOverTime:'Constats dans le temps',changeLog:'JOURNAL / CORRECTIONS',allSessionFixes:'Corrections de la session',modelConfiguration:'CONFIGURATION DU MODÈLE',providerSignal:'État du fournisseur',testConnection:'Tester la connexion',connection:'Connecté',testCase:'cas de test',approvedTests:'tests approuvés',priorityHigh:'Priorité',noImpact:'Aucun fichier affecté',repositoryFiles:'Fichiers du dépôt',browseFiles:'Parcourir les fichiers',linkedTest:'ID du test lié',execution:'Dernière exécution',offline:'Serveur indisponible' },
  es: { dashboard:'Panel', analysis:'Análisis', improvements:'Mejoras', history:'Historial', charts:'Gráficos', graph:'Grafo de dependencias', scenarios:'Escenarios', tests:'Pruebas', requirements:'Requisitos', projects:'Proyectos', settings:'Configuración', signout:'Cerrar sesión', signIn:'Iniciar sesión', signUp:'Crear cuenta', openConsole:'Abrir consola', startFree:'Empezar', heroTitle:'Mira el siguiente paso antes de cambiar tu código.', heroBody:'ORACLE mapea la arquitectura, encuentra riesgos y convierte cambios en rutas claras.', enter:'Entrar a la consola', explore:'Explorar señal', files:'Archivos', lines:'Líneas', problems:'Problemas', health:'Salud del proyecto', runAnalysis:'Ejecutar análisis', noProject:'Selecciona un proyecto', noAnalysis:'Sin análisis', createProject:'Crear proyecto', upload:'Subir ZIP', importGit:'Importar Git', newRequirement:'Nuevo requisito', suggest:'Sugerir pruebas', runTests:'Ejecutar pruebas', save:'Guardar', cancel:'Cancelar', loading:'Cargando…', retry:'Intentar de nuevo', empty:'Aún no hay datos', noRepo:'Añade un repositorio antes del análisis.', live:'API real', demo:'Demo', liveAI:'IA activa', refresh:'Actualizar', delete:'Eliminar', apply:'Aplicar', preview:'Vista previa', approve:'Aprobar', reject:'Rechazar', filter:'Filtrar', all:'Todos', title:'Título', description:'Descripción', priority:'Prioridad', language:'Idioma', provider:'Proveedor', model:'Modelo', connected:'Conectado', unavailable:'No disponible', signoutConfirm:'¿Cerrar sesión?', back:'Atrás', create:'Crear', details:'Detalles', close:'Cerrar',menu:'Navegación',active:'ACTIVO',missionOverview:'Resumen de misión',priorityFindings:'Hallazgos prioritarios',telemetry:'TELEMETRÍA',trajectory:'Trayectoria del análisis',requirementsTrace:'Seguimiento de requisitos',recentRuns:'Pruebas recientes',newProject:'Nuevo proyecto',noFindings:'No hay hallazgos que coincidan',priorityEngine:'MOTOR DE PRIORIDADES / IA',getSuggestions:'Obtener sugerencias',decisionLab:'LABORATORIO DE DECISIONES / IA',changeDescription:'Descripción del cambio',suggestApproaches:'Sugerir enfoques',noScenarios:'Sin escenarios generados',verification:'VERIFICACIÓN / SANDBOX',detectedFrameworks:'MARCOS DETECTADOS',sandboxStatus:'ESTADO DEL SANDBOX',runHistory:'Historial de ejecuciones',selectNode:'Selecciona un nodo',selectedNode:'NODO SELECCIONADO',affectedFiles:'Archivos afectados',severityDistribution:'Distribución de gravedad',languageCoverage:'Cobertura de idiomas',findingsOverTime:'Hallazgos a lo largo del tiempo',changeLog:'REGISTRO / CORRECCIONES',allSessionFixes:'Todas las correcciones de sesión',modelConfiguration:'CONFIGURACIÓN DEL MODELO',providerSignal:'Estado del proveedor',testConnection:'Probar conexión',connection:'Conectado',testCase:'casos de prueba',approvedTests:'pruebas aprobadas',priorityHigh:'Prioridad',noImpact:'No hay archivos afectados',repositoryFiles:'Archivos del repositorio',browseFiles:'Explorar archivos',linkedTest:'ID de prueba vinculada',execution:'Última ejecución',offline:'Servidor no disponible' },
};

const ICONS = { download:'M19 9h-4V3H9v6H5l7 7 7-7zM5 18v2h14v-2H5z',grid:'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z', scan:'M4 4h6v2H6v4H4V4zm10 0h6v6h-2V6h-4V4zM4 14h2v4h4v2H4v-6zm14 0h2v6h-6v-2h4v-4z', orbit:'M12 2a10 10 0 1 0 10 10M12 6a6 6 0 1 0 6 6', spark:'M12 2l1.8 6.2L20 10l-6.2 1.8L12 18l-1.8-6.2L4 10l6.2-1.8L12 2z', graph:'M4 18V6m0 12h16M8 15l3-4 3 2 4-6', list:'M5 6h14M5 12h14M5 18h14M3 6h.01M3 12h.01M3 18h.01', flask:'M9 3h6M10 3v6l-5 9a2 2 0 0 0 1.8 3h10.4A2 2 0 0 0 19 18l-5-9V3M7 16h10', check:'M5 12l4 4L19 6', settings:'M12 3v3m0 12v3m9-9h-3M6 12H3m15.36-6.36-2.12 2.12M7.76 16.24l-2.12 2.12m12.72 0-2.12-2.12M7.76 7.76 5.64 5.64M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8z', plus:'M12 5v14M5 12h14', arrow:'M5 12h14m-6-6 6 6-6 6', upload:'M12 16V4m0 0L8 8m4-4 4 4M5 16v3h14v-3', trash:'M5 7h14m-9 4v6m4-6v6M9 7V4h6v3m-8 0 1 14h8l1-14', close:'M6 6l12 12M18 6 6 18', menu:'M4 6h16M4 12h16M4 18h16', info:'M12 16v-4m0-4h.01M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18' };
const icon = (name, cls='') => `<svg class="svg-icon ${cls}" viewBox="0 0 24 24" aria-hidden="true"><path d="${ICONS[name] || ICONS.info}" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>`;
const esc = (v='') => String(v).replace(/[&<>"']/g, (c) => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#039;'}[c]));
const t = (key) => STRINGS[state.lang]?.[key] || STRINGS.en[key] || key;
const path = () => window.location.pathname.replace(/\/$/, '') || '/';
const appPath = (name='') => `/app${name ? `/${name}` : ''}`;

const state = { lang: localStorage.getItem('oracle.lang') || 'en', user: null, projects: [], projectId: Number(sessionStorage.getItem('oracle.project') || 0) || null, project: null, loading: false, error: '', authUnavailable: false, analysis: null, dashboard: null, graph: null, requirements: [], traceability: [], scenarios: [], testPlan: null, testRuns: [], fixes: [], ai: null, filter: 'all', search: '', chartType: 'severity' };
let testPoll = null;
let pendingFix = null;

function setLang(lang) { state.lang = LANGS[lang] ? lang : 'en'; localStorage.setItem('oracle.lang', state.lang); document.documentElement.lang = state.lang; document.documentElement.dir = state.lang === 'ar' ? 'rtl' : 'ltr'; document.body.classList.toggle('rtl', state.lang === 'ar'); render(); }
function loadingView(label=t('loading')) { return `<div class="loading-row"><span class="spinner"></span>${esc(label)}</div>`; }
function emptyView(title=t('empty'), body='', action='') { return `<div class="empty"><div class="empty-symbol">${icon('orbit')}</div><h3>${esc(title)}</h3><p class="tiny">${esc(body)}</p>${action}</div>`; }
function errorView(message=state.error) { return `<div class="alert">${esc(message)} <button class="btn btn-ghost btn-small" data-action="reload">${esc(t('retry'))}</button></div>`; }
function toast(message, kind='success') { const el = document.createElement('div'); el.className = `toast ${kind}`; el.textContent = message; document.querySelector('#toasts').append(el); setTimeout(() => el.remove(), 5000); }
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
  const id = state.projectId; state.project = state.projects.find((p) => p.id === id) || await api.get(`/projects/${id}`);
  const jobs = await api.get(`/projects/${id}/analyses`); state.analysis = jobs?.[0] || null;
  if (path() === appPath() || path() === appPath('')) state.dashboard = await api.get(`/projects/${id}/dashboard`);
}
async function safeLoad(fn, fallback = null) { try { return await fn(); } catch (e) { if (e instanceof ApiError && e.status === 401) { setToken(null); state.user = null; } state.error = e.message; return fallback; } }

function publicNav() { return `<div class="hero-nav"><a class="brand" href="/"><img src="/oracle.svg" alt=""/><span>PROJECT ORACLE<small>CODE INTELLIGENCE / 01</small></span></a><div class="top-actions"><select class="select-small" data-lang aria-label="${esc(t('language'))}">${Object.entries(LANGS).map(([k,v]) => `<option value="${k}" ${state.lang===k?'selected':''}>${v}</option>`).join('')}</select><a href="/login" class="btn btn-ghost">${icon('arrow')}${esc(t('signIn'))}</a></div></div>`; }
function scene() { return `<div class="scene" aria-label="Animated orbital mission scene"><div class="scene-readout">ORBITAL LINK / ONLINE</div><div class="orbit"><i class="satellite"></i></div><div class="orbit two"><i class="satellite"></i></div><div class="planet"></div><div class="scene-label">SIGNAL PATH · ARCHITECTURE FIELD</div></div>`; }

function renderLanding() { return `<main class="hero"><header>${publicNav()}</header><section class="hero-main"><div class="hero-copy"><div class="eyebrow">${esc(t('mission'))}</div><h1>${esc(t('heroTitle').split(' ').slice(0,-3).join(' '))} <span class="gradient-text">${esc(t('heroTitle').split(' ').slice(-3).join(' '))}</span></h1><p>${esc(t('heroBody'))}</p><div class="hero-actions"><a class="btn btn-primary" href="/signup">${icon('arrow')}${esc(t('startFree'))}</a><a class="btn btn-secondary" href="/login">${esc(t('openConsole'))}</a></div><div class="hero-meta"><span>● STATIC ANALYSIS</span><span>◎ IMPACT SCENARIOS</span><span>◇ TRACEABLE TESTS</span></div></div>${scene()}</section></main><section class="feature-grid grid grid-3"><article class="panel feature-card"><div class="metric-icon">${icon('scan')}</div><div class="panel-kicker">01 / MAP</div><h2 class="panel-title">Architecture, in focus.</h2><p>Understand files, dependencies, hot spots, and impact paths from one calm workspace.</p></article><article class="panel feature-card"><div class="metric-icon">${icon('spark')}</div><div class="panel-kicker">02 / SIMULATE</div><h2 class="panel-title">Compare the next move.</h2><p>Turn a change description into risk-aware implementation scenarios with useful assumptions.</p></article><article class="panel feature-card"><div class="metric-icon">${icon('flask')}</div><div class="panel-kicker">03 / VERIFY</div><h2 class="panel-title">Trace every decision.</h2><p>Connect requirements, test cases, sandbox runs, findings, and applied fixes.</p></article></section>`; }

function renderAuth(mode) { const signup = mode === 'signup'; return `<main class="auth-layout"><section class="auth-visual"><a class="brand" href="/"><img src="/oracle.svg" alt=""/><span>PROJECT ORACLE<small>MISSION CONTROL FOR CODE</small></span></a><div>${scene()}<div class="eyebrow" style="margin-top:24px">${esc(t('mission'))}</div><p class="page-subtitle">${esc(t('heroBody'))}</p></div><small class="muted">API endpoint · ${esc(safeApiBase)}</small></section><section class="auth-form-wrap"><form class="auth-form panel panel-pad" data-form="auth"><div class="eyebrow">${signup ? 'NEW OPERATOR / 01' : 'OPERATOR ACCESS / 01'}</div><h1>${esc(signup ? t('signUp') : t('signIn'))}</h1><p class="page-subtitle">${signup ? 'Create a private workspace for your codebase.' : 'Resume your analysis workspace.'}</p><div class="field"><label for="email">Email</label><input class="input" id="email" name="email" type="email" autocomplete="email" required /></div>${signup ? `<div class="field"><label for="username">Username</label><input class="input" id="username" name="username" minlength="3" required /></div>` : ''}<div class="field"><label for="password">Password</label><input class="input" id="password" name="password" type="password" minlength="${signup?10:1}" maxlength="128" autocomplete="${signup?'new-password':'current-password'}" required />${signup?'<small class="tiny muted">Use at least 10 characters.</small>':''}</div>${signup ? `<div class="field"><label for="full_name">Full name <span class="muted">(optional)</span></label><input class="input" id="full_name" name="full_name" /></div>` : ''}<div id="form-error"></div><button class="btn btn-primary" type="submit">${icon('arrow')}${esc(signup ? t('signUp') : t('signIn'))}</button><p class="tiny muted" style="margin-top:18px">${signup ? `Already have an account? <a href="/login" style="color:var(--cyan)">${esc(t('signIn'))}</a>` : `Need an account? <a href="/signup" style="color:var(--cyan)">${esc(t('signUp'))}</a>`}</p></form></section></main>`; }

const navItems = [['','dashboard','dashboard','grid'],['analysis','analysis','analysis','scan'],['improvements','improvements','improvements','spark'],['graph','graph','graph','graph'],['scenarios','scenarios','scenarios','orbit'],['tests','tests','tests','flask'],['requirements','requirements','requirements','list'],['charts','charts','charts','grid'],['history','history','history','list'],['settings','settings','settings','settings']];
function renderShell(content, active='') { 
  const p = selectedProject(); 
  return `<div class="app-shell">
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
        <a class="top-nav-link" href="${appPath('projects')}">${icon('plus','nav-icon')}<span>${esc(t('projects'))}</span></a>
        <div class="top-status-badge">
          <span class="status-dot"></span>
          <span>${esc(state.ai?.active || t('live'))}</span>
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
function renderDashboard() { 
  const d = state.dashboard; 
  const la = d?.latest_analysis; 
  if (!d) return state.loading ? loadingView() : noProjectPage(); 
  const m = la?.metrics || {}; 
  const findings = la?.top_findings || []; 
  return `<div class="page-head">
    <div>
      <div class="eyebrow">${esc(t('dashboard'))} / ${esc(d.project.name)}</div>
      <h1 class="page-title">${esc(t('missionOverview'))}</h1>
      <p class="page-subtitle">${la ? esc(la.summary || 'Latest analysis signal is ready.') : esc(t('noAnalysis'))}</p>
    </div>
    <div class="toolbar">
      <button class="btn btn-primary" data-action="run-analysis">${icon('scan')}${esc(t('runAnalysis'))}</button>
      <a class="btn btn-secondary" href="${appPath('projects')}">${icon('grid')}${esc(t('projects'))}</a>
    </div>
  </div>
  ${!la ? `<div class="alert info" style="margin-bottom:16px">${esc(t('noRepo'))}</div>` : ''}
  <div class="grid grid-4" style="margin-bottom:16px">
    ${statsCard(t('files'), m.files_analyzed ?? '—','grid')}
    ${statsCard(t('lines'), m.total_lines ?? '—','list')}
    ${statsCard(t('problems'), Object.values(m.findings_by_severity || {}).reduce((a,b)=>a+b,0) || '0','scan')}
    ${statsCard(t('health'), la ? (state.lang==='ar'?'جاهز':'READY') : '—','spark')}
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
      ${findings.length ? findings.slice(0,5).map((f) => `<div class="finding"><div class="finding-top">${severityBadge(f.severity)}<div><div class="finding-title">${esc(f.title)}</div><div class="finding-meta"><span>${esc(f.file_path)}</span><span>${state.lang==='ar'?'السطر':'line'} ${esc(f.line_start || '—')}</span></div></div></div></div>`).join('') : emptyView(t('noAnalysis'))}
    </section>
    <section class="panel panel-pad">
      <div class="section-row">
        <div>
          <div class="panel-kicker">${esc(t('telemetry'))}</div>
          <h2 class="panel-title">${esc(t('trajectory'))}</h2>
        </div>
        <a class="btn btn-ghost btn-small" href="${appPath('charts')}">${esc(t('charts'))}${icon('arrow')}</a>
      </div>
      ${renderTrend(d.analysis_history || [])}
    </section>
  </div>
  <div class="grid grid-2" style="margin-top:16px">
    <section class="panel panel-pad">
      <div class="section-row">
        <h2 class="panel-title">${esc(t('requirementsTrace'))}</h2>
        <a class="btn btn-ghost btn-small" href="${appPath('requirements')}">${esc(t('requirements'))}</a>
      </div>
      <div class="metric">${d.requirements?.count ?? 0}</div>
      <div class="metric-label">${d.requirements?.count ?? 0} ${esc(t('requirements'))} · ${d.requirements?.approved_tests ?? 0} ${esc(t('approvedTests'))}</div>
    </section>
    <section class="panel panel-pad">
      <div class="section-row">
        <h2 class="panel-title">${esc(t('recentRuns'))}</h2>
        <a class="btn btn-ghost btn-small" href="${appPath('tests')}">${esc(t('tests'))}</a>
      </div>
      ${d.test_runs?.length ? d.test_runs.slice(0,3).map((r) => `<div class="score"><span>${esc(r.framework)} · ${fmtDate(r.at)}</span>${severityBadge(r.status)}</div>`).join('') : `<p class="tiny muted">${esc(t('empty'))}</p>`}
    </section>
  </div>`; 
}
function renderTrend(history) { 
  if (!history?.length) return emptyView('No trajectory yet','Run a second analysis to see the signal move.'); 
  const max = Math.max(1,...history.flatMap((x) => ['critical','high','medium','low'].map((k) => x[k] || 0))); 
  const w=560,h=210; 
  
  if (history.length === 1) {
    const item = history[0];
    const total = (item.critical||0) + (item.high||0) + (item.medium||0) + (item.low||0);
    return `<div style="padding:18px 12px">
      <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:12px">
        <span class="badge info">Scan 01 Baseline Recorded</span>
        <span class="tiny muted">${total} total findings</span>
      </div>
      <div class="grid grid-4" style="gap:10px;margin-bottom:14px">
        <div class="score"><span class="badge critical">critical</span><strong>${item.critical||0}</strong></div>
        <div class="score"><span class="badge high">high</span><strong>${item.high||0}</strong></div>
        <div class="score"><span class="badge medium">medium</span><strong>${item.medium||0}</strong></div>
        <div class="score"><span class="badge low">low</span><strong>${item.low||0}</strong></div>
      </div>
      <svg class="chart-svg" viewBox="0 0 ${w} 70" role="img" aria-label="Finding baseline">
        <line x1="20" y1="35" x2="${w-20}" y2="35" stroke="#263750" stroke-dasharray="4 4" />
        <circle cx="${w/2}" cy="35" r="8" fill="#6de5ed" filter="drop-shadow(0 0 8px #6de5ed)" />
        <text x="${w/2}" y="60" text-anchor="middle" fill="#8b9ab2" font-size="11" font-family="DM Sans">Initial scan established · Run another analysis to track velocity</text>
      </svg>
    </div>`;
  }

  const pts = (key) => history.map((x,i) => `${20+(i/(Math.max(1,history.length-1)))*(w-40)},${h-24-(x[key]||0)/max*(h-48)}`).join(' '); 
  return `<svg class="chart-svg" viewBox="0 0 ${w} ${h}" role="img" aria-label="Finding history">
    <path d="M20 ${h-24}H${w-20}" stroke="#263750"/>
    <polyline points="${pts('critical')}" fill="none" stroke="#ff8492" stroke-width="3" stroke-linecap="round"/>
    <polyline points="${pts('high')}" fill="none" stroke="#f4bc71" stroke-width="2.5" stroke-linecap="round"/>
    <polyline points="${pts('medium')}" fill="none" stroke="#a88bff" stroke-width="2" stroke-linecap="round"/>
    <polyline points="${pts('low')}" fill="none" stroke="#6de5ed" stroke-width="2" stroke-linecap="round"/>
    <text x="20" y="20" fill="#8b9ab2" font-size="11" font-family="DM Mono">${history.length} scans · ${max} max findings</text>
  </svg>`; 
}

function renderProjects() { return `<div class="page-head"><div><div class="eyebrow">ORBITAL WORKSPACE / SOURCES</div><h1 class="page-title">${esc(t('projects'))}</h1><p class="page-subtitle">Connect a repository, choose an active signal, and send it through analysis.</p></div><div class="toolbar"><button class="btn btn-secondary" data-action="create-demo">${icon('orbit')}${esc(t('demo'))}</button><button class="btn btn-primary" data-action="new-project">${icon('plus')}${esc(t('createProject'))}</button></div></div>${state.error ? errorView() : ''}<div class="grid grid-2">${state.projects.map((p) => `<article class="panel panel-pad"><div class="section-row"><div><span class="badge ${p.is_demo?'demo':'info'}">${p.is_demo?esc(t('demo')):esc(p.repository_type || 'workspace')}</span> <span class="badge ${p.repository_path ? 'success' : 'medium'}" style="font-size:10px">${p.repository_path ? '● Code Ready' : '○ Empty Repo'}</span><h2 class="panel-title" style="margin-top:10px">${esc(p.name)}</h2></div><button class="icon-btn" data-action="delete-project" data-id="${p.id}" aria-label="${esc(t('delete'))}">${icon('trash')}</button></div><p class="tiny muted">${esc(p.description || 'No description')}</p><div class="finding-meta"><span>${esc(p.repository_url || p.repository_type || 'No repository')}</span><span>${fmtDate(p.created_at)}</span></div><div class="toolbar" style="margin-top:18px"><button class="btn ${state.projectId===p.id?'btn-primary':'btn-secondary'} btn-small" data-action="select-project" data-id="${p.id}">${state.projectId===p.id?'● ACTIVE':esc(t('openConsole'))}</button><button class="btn btn-ghost btn-small" data-action="browse-files" data-id="${p.id}">Browse files</button><button class="btn btn-ghost btn-small" data-action="connect-git" data-id="${p.id}">${esc(t('importGit'))}</button><label class="btn btn-ghost btn-small">${icon('upload')}${esc(t('upload'))}<input type="file" accept=".zip,application/zip" data-upload="${p.id}" aria-label="${esc(t('upload'))}" /></label><a href="${safeApiBase}/api/v1/projects/${p.id}/download" download class="btn btn-download btn-small" style="text-decoration:none">${icon('download')} Download ZIP</a></div></article>`).join('') || emptyView(t('empty'), 'Create your first project to establish an orbital workspace.')}</div>`; }
function renderAnalysis() { const job=state.analysis; if (!job) return `<div class="page-head"><div><div class="eyebrow">STATIC SIGNAL / 01</div><h1 class="page-title">${esc(t('analysis'))}</h1><p class="page-subtitle">Run deterministic analysis against the selected repository.</p></div><button class="btn btn-primary" data-action="run-analysis">${icon('scan')}${esc(t('runAnalysis'))}</button></div>${emptyView(t('noAnalysis'), 'The first scan creates the finding map, graph, and coverage data.')}`; const findings=(job.findings||[]).filter((f)=>state.filter==='all'||f.severity===state.filter).filter((f)=>!state.search||`${f.title} ${f.file_path}`.toLowerCase().includes(state.search.toLowerCase())); return `<div class="page-head"><div><div class="eyebrow">STATIC SIGNAL / ${esc(job.status)}</div><h1 class="page-title">${esc(t('analysis'))}</h1><p class="page-subtitle">${esc(job.summary || '')}</p></div><button class="btn btn-primary" data-action="run-analysis">${icon('scan')}${esc(t('runAnalysis'))}</button></div>${job.ai_summary ? `<div class="alert info" style="margin-bottom:16px"><strong>${esc(job.ai_source || 'AI summary')}</strong><br/>${esc(job.ai_summary)}</div>`:''}<div class="panel panel-pad"><div class="section-row"><div class="toolbar"><select class="select-small" data-filter aria-label="${esc(t('filter'))}">${['all','critical','high','medium','low','info'].map((x)=>`<option value="${x}" ${state.filter===x?'selected':''}>${esc(x==='all'?t('all'):x)}</option>`).join('')}</select><input class="input search" data-search placeholder="Search title or file" value="${esc(state.search)}" /></div><span class="pill" id="finding-count">${findings.length} / ${(job.findings||[]).length}</span></div><div id="findings-list">${findings.length ? findings.map((f,i)=>renderFinding(f,job,i)).join('') : emptyView('No findings match this filter')}</div></div>`; }
function renderFinding(f,job,index) { const originalIndex=(job.findings||[]).indexOf(f); return `<article class="finding"><div class="finding-top">${severityBadge(f.severity)}<div style="flex:1"><div class="finding-title">${esc(f.title)}</div><div class="finding-meta"><span>${esc(f.rule_id)}</span><span>${esc(f.file_path)}:${esc(f.line_start||'—')}</span><span>${Math.round((f.confidence||0)*100)}% confidence</span></div></div><button class="btn btn-ghost btn-small" data-action="generate-fix" data-job="${job.id}" data-index="${originalIndex>=0?originalIndex:index}">${icon('spark')}${esc(t('preview'))}</button></div><p class="details">${esc(f.explanation || f.recommendation || '')}</p><details><summary class="tiny muted">${esc(t('details'))}</summary><pre class="code">${esc(f.evidence || f.recommendation || 'No evidence attached.')}</pre></details></article>`; }
function renderImprovements() { if(!state.analysis) return noProjectPage(); return `<div class="page-head"><div><div class="eyebrow">PRIORITY ENGINE / AI</div><h1 class="page-title">${esc(t('improvements'))}</h1><p class="page-subtitle">Generate a ranked, explainable next-step list from the latest analysis.</p></div><button class="btn btn-primary" data-action="improvements">${icon('spark')}Get suggestions</button></div><div id="improvements-result">${emptyView('Ready for a signal','The suggestions will be grounded in the latest static findings.')}</div>`; }
function renderScenarios() { const batches=Object.groupBy ? Object.groupBy(state.scenarios,s=>s.batch_id) : state.scenarios.reduce((a,s)=>((a[s.batch_id]??=[]).push(s),a),{}); return `<div class="page-head"><div><div class="eyebrow">DECISION LAB / AI</div><h1 class="page-title">${esc(t('scenarios'))}</h1><p class="page-subtitle">Describe a change and compare implementation paths. Scores are estimates.</p></div></div><form class="panel panel-pad" data-form="scenario"><div class="field"><label for="change">Change description</label><textarea class="textarea" id="change" name="change" minlength="10" required placeholder="Add a login rate limit, introduce a cache, or move the persistence layer…"></textarea></div><button class="btn btn-primary" type="submit">${icon('spark')}Suggest approaches</button></form><div id="scenario-list" style="margin-top:16px">${state.scenarios.length ? Object.entries(batches).map(([batch,rows])=>`<section style="margin-bottom:18px"><div class="section-row"><div><div class="panel-kicker">${esc(batch.slice(0,12))} · ${esc(rows[0]?.source||'estimate')}</div><h2 class="panel-title">${esc(rows[0]?.change_description||'Decision')}</h2></div><button class="btn btn-ghost btn-small" data-action="delete-scenario" data-id="${esc(batch)}">${esc(t('delete'))}</button></div><div class="grid grid-3 scenario-grid">${rows.map((s,i)=>renderScenario(s,i)).join('')}</div></section>`).join('') : emptyView('No scenarios generated','Your next design decision will appear here.')}</div>`; }
function renderScenario(s,i) { return `<article class="panel scenario-card"><div class="scenario-num">PATH 0${i+1} · ${esc(s.source || 'estimate')}</div><h2 class="panel-title" style="margin:10px 0">${esc(s.title)}</h2><p class="details">${esc(s.approach)}</p><div class="score"><span>Complexity</span><strong>${score(s.complexity)} / 10</strong></div><div class="score"><span>Risk</span><strong>${score(s.risk)} / 10</strong></div><div class="score"><span>Maintainability</span><strong>${score(s.maintainability)} / 10</strong></div><div class="score"><span>Effort</span><strong>${score(s.effort_hours_low)}–${score(s.effort_hours_high)}h</strong></div><details style="margin-top:13px"><summary class="tiny">Pros, cons & impact</summary><p class="tiny muted">${esc((s.pros||[]).join(' · '))}</p><p class="tiny muted">${esc((s.cons||[]).join(' · '))}</p><p class="tiny muted">${esc(s.performance_impact||'')}</p></details></article>`; }
function renderRequirements() { const trace=new Map(state.traceability.flatMap(r=>(r.tests||[]).map(x=>[x.id,x]))); return `<div class="page-head"><div><div class="eyebrow">TRACEABILITY / REQUIREMENTS</div><h1 class="page-title">${esc(t('requirements'))}</h1><p class="page-subtitle">Capture intent, suggest test cases, review links, and inspect real sandbox execution evidence.</p></div><button class="btn btn-primary" data-action="new-requirement">${icon('plus')}${esc(t('newRequirement'))}</button></div><div class="grid" style="gap:12px">${state.requirements.length ? state.requirements.map((r)=>`<article class="panel panel-pad"><div class="section-row"><div><span class="badge info">${esc(r.key)}</span><h2 class="panel-title" style="margin-top:9px">${esc(r.title)}</h2></div><span class="badge ${esc(r.priority)}">${esc(r.priority)}</span></div><p class="details">${esc(r.description)}</p><div class="section-row"><span class="tiny muted">${r.test_cases?.length||0} test cases · ${(state.traceability.find(x=>x.requirement.id===r.id)?.state||'not_executed').replaceAll('_',' ')}</span><div class="toolbar"><button class="btn btn-ghost btn-small" data-action="add-test" data-id="${r.id}">${icon('plus')}Add test</button><button class="btn btn-secondary btn-small" data-action="suggest-tests" data-id="${r.id}">${icon('spark')}${esc(t('suggest'))}</button></div></div>${r.test_cases?.length ? `<div class="table-wrap"><table><thead><tr><th>Title</th><th>Kind</th><th>Review</th><th>Linked test ID</th><th>Latest execution</th><th></th></tr></thead><tbody>${r.test_cases.map((x)=>{const evidence=trace.get(x.id);return `<tr><td>${esc(x.title)}<br/><small class="muted">${esc(x.expected_result||'')}</small></td><td>${esc(x.kind)}</td><td>${severityBadge(x.status)}</td><td><form class="toolbar" data-form="link-test" data-id="${x.id}"><input class="input" name="linked_test_id" value="${esc(x.linked_test_id||'')}" placeholder="tests/test_x.py::test_name" aria-label="Linked test id" style="min-width:170px;padding:7px"/><button class="btn btn-ghost btn-small">${esc(t('save'))}</button></form></td><td>${severityBadge(evidence?.execution||'not_run')}${evidence?.evidence?`<br/><small class="muted">${esc(evidence.evidence)}</small>`:''}</td><td><div class="toolbar"><button class="btn btn-ghost btn-small" data-action="review-test" data-id="${x.id}" data-status="approved">${esc(t('approve'))}</button><button class="icon-btn" data-action="delete-test-case" data-id="${x.id}" aria-label="${esc(t('delete'))}">${icon('trash')}</button></div></td></tr>`}).join('')}</tbody></table></div>`:''}</article>`).join('') : emptyView(t('empty'), 'Write the intent behind your next change.')}</div>`; }
function renderTests() { const p=state.testPlan; return `<div class="page-head"><div><div class="eyebrow">VERIFICATION / SANDBOX</div><h1 class="page-title">${esc(t('tests'))}</h1><p class="page-subtitle">Approval-gated runs execute only in the configured Docker sandbox.</p></div><button class="btn btn-primary" data-action="create-test" ${!p?.detected?.length?'disabled':''}>${icon('flask')}${esc(t('runTests'))}</button></div>${p ? `<div class="grid grid-2" style="margin-bottom:16px"><section class="panel panel-pad"><div class="panel-kicker">DETECTED FRAMEWORKS</div>${p.detected?.length ? p.detected.map((x)=>`<div class="score"><span>${esc(x.label)}<br/><small class="muted">${esc(x.evidence)}</small></span><strong>${esc(x.framework)}</strong></div>`).join('') : `<p class="tiny muted">${esc(t('empty'))}</p>`}</section><section class="panel panel-pad"><div class="panel-kicker">SANDBOX STATUS</div><h2 class="panel-title" style="margin:11px 0">${p.sandbox?.available ? 'Ready to run' : esc(t('unavailable'))}</h2><p class="details">${esc(p.sandbox?.reason || '')}</p><p class="tiny muted">Supported runners: pytest and Node.js built-in node:test. Requirement cases are matched to real test IDs after a run.</p></section></div>` : loadingView()}<section class="panel panel-pad"><div class="section-row"><h2 class="panel-title">Run history</h2><button class="btn btn-ghost btn-small" data-action="load-tests">${esc(t('refresh'))}</button></div>${state.testRuns.length ? state.testRuns.map((r)=>`<article class="finding"><div class="finding-top">${severityBadge(r.status)}<div style="flex:1"><div class="finding-title">${esc(r.framework)} · ${fmtDate(r.created_at)}</div><div class="finding-meta"><span>${esc(r.command_display)}</span><span>${r.tests_passed??'—'}/${r.tests_total??'—'} passed</span></div></div>${['awaiting_approval','queued','running'].includes(r.status) ? `<div class="toolbar">${r.status==='awaiting_approval'?`<button class="btn btn-ghost btn-small" data-action="approve-test" data-id="${r.id}">${esc(t('approve'))}</button>`:''}<button class="btn btn-danger btn-small" data-action="cancel-test" data-id="${r.id}">${esc(t('cancel'))}</button></div>`:''}</div>${r.blocked_reason?`<p class="details">${esc(r.blocked_reason)}</p>`:''}${r.stdout||r.stderr?`<details style="margin-top:10px"><summary class="tiny">${esc(t('details'))}</summary><pre class="code">${esc((r.stdout||'')+'\n'+(r.stderr||''))}</pre></details>`:''}</article>`).join('') : emptyView(t('empty'), 'Test runs will appear once the plan detects a supported framework.')}</section>`; }
function renderGraph() { const nodes=state.graph?.nodes||[];return `<div class="page-head"><div><div class="eyebrow">ARCHITECTURE / IMPACT</div><h1 class="page-title">${esc(t('graph'))}</h1><p class="page-subtitle">Select a node to inspect its transitive import impact.</p></div><button class="btn btn-secondary" data-action="load-graph">${esc(t('refresh'))}</button></div><div class="graph-layout"><div class="panel panel-pad"><canvas class="graph-canvas" id="graph-canvas" width="900" height="520" aria-label="Dependency graph visualization"></canvas><div class="field graph-node-picker"><label for="graph-node">Choose a dependency node</label><select class="select" id="graph-node" data-graph-node ${nodes.length?'':'disabled'}><option value="">${nodes.length?'Select a file':'No graph nodes available'}</option>${nodes.map(n=>`<option value="${esc(n.id)}">${esc(n.label)}</option>`).join('')}</select></div></div><aside class="panel graph-detail" id="graph-detail">${emptyView('Select a node','The graph becomes interactive after an analysis.')}</aside></div>`; }
function renderCharts() { const d=state.dashboard, types=[['severity','Severity'],['donut','Donut'],['history','History']]; return `<div class="page-head"><div><div class="eyebrow">TELEMETRY / VISUALS</div><h1 class="page-title">${esc(t('charts'))}</h1><p class="page-subtitle">Explore real analysis counts, language coverage, and historical signals.</p></div><button class="btn btn-secondary" data-action="refresh-dashboard">${esc(t('refresh'))}</button></div>${d?.latest_analysis ? `<div class="tabs" role="tablist">${types.map(([key,label])=>`<button class="tab ${state.chartType===key?'active':''}" role="tab" aria-selected="${state.chartType===key}" data-chart="${key}">${label}</button>`).join('')}</div><div class="grid grid-2"><section class="panel panel-pad"><div class="section-row"><h2 class="panel-title">${state.chartType==='history'?'Finding trajectory':'Severity distribution'}</h2><span class="pill">${d.latest_analysis.metrics.files_analyzed} files analyzed</span></div>${state.chartType==='history'?renderTrend(d.analysis_history||[]):state.chartType==='donut'?renderDonut(d.latest_analysis.metrics.findings_by_severity||{}):renderBars(d.latest_analysis.metrics.findings_by_severity || {})}</section><section class="panel panel-pad"><div class="section-row"><h2 class="panel-title">Language coverage</h2><span class="tiny muted">${Object.keys(d.latest_analysis.coverage?.languages||{}).length} languages</span></div>${renderLanguageBars(d.latest_analysis.coverage?.languages || {})}<div class="tiny muted" style="margin-top:15px">Each language reports the parser mode, analyzed lines, and syntax errors.</div></section></div><section class="panel panel-pad" style="margin-top:16px"><div class="section-row"><h2 class="panel-title">Findings over time</h2><span class="tiny muted">${(d.analysis_history||[]).length} stored analysis runs</span></div>${renderTrend(d.analysis_history || [])}</section>` : emptyView(t('noAnalysis'), 'Run an analysis to populate the charts.')}`; }
function renderBars(values) { const max=Math.max(1,...Object.values(values)); return Object.entries(values).map(([k,v])=>`<div class="score"><span>${severityBadge(k)}</span><div style="flex:1;margin:0 12px"><div class="progress"><span style="width:${v/max*100}%"></span></div></div><strong>${v}</strong></div>`).join('') || `<p class="muted tiny">No findings.</p>`; }
function renderDonut(values) { const palette={critical:'#ff8492',high:'#f4bc71',medium:'#a88bff',low:'#6de5ed',info:'#7de0b0'}; const items=Object.entries(values),total=items.reduce((n,[,v])=>n+Number(v||0),0)||1; let offset=0; const arcs=items.map(([name,value])=>{const len=Number(value||0)/total*100;const p=`<circle cx="70" cy="70" r="52" fill="none" stroke="${palette[name]||'#8b9ab2'}" stroke-width="16" stroke-dasharray="${len*3.27} 327" stroke-dashoffset="-${offset*3.27}" transform="rotate(-90 70 70)"/>`;offset+=len;return p;}).join('');return `<div class="grid grid-2" style="align-items:center"><svg viewBox="0 0 140 140" role="img" aria-label="${total} findings by severity">${arcs}<text x="70" y="68" text-anchor="middle" fill="#edf4ff" font-size="22" font-family="DM Mono">${total}</text><text x="70" y="86" text-anchor="middle" fill="#8b9ab2" font-size="9">FINDINGS</text></svg><div>${items.map(([k,v])=>`<div class="score"><span>${severityBadge(k)}</span><strong>${v}</strong></div>`).join('')}</div></div>`; }
function renderLanguageBars(values) { return Object.entries(values).map(([k,v])=>`<div class="score"><span>${esc(k)}</span><div style="flex:1;margin:0 12px"><div class="progress"><span style="width:${Math.min(100,(v.files||0)/Math.max(1,...Object.values(values).map(x=>x.files||0))*100)}%"></span></div></div><strong>${v.files||0}</strong></div>`).join('') || `<p class="muted tiny">No language data.</p>`; }
function renderHistory() { return `<div class="page-head"><div><div class="eyebrow">CHANGE LOG / FIXES</div><h1 class="page-title">${esc(t('history'))}</h1><p class="page-subtitle">Every applied change keeps its original content available for review and revert.</p></div><div class="toolbar">${state.projectId ? `<a href="${safeApiBase}/api/v1/projects/${state.projectId}/download" download class="btn btn-download" style="text-decoration:none">${icon('download')} Download Modified ZIP</a>` : ''}</div></div><section class="panel panel-pad">${state.fixes.length ? state.fixes.map((f)=>`<article class="finding"><div class="finding-top">${severityBadge(f.severity||'info')}<div style="flex:1"><div class="finding-title">${esc(f.title||f.file_path)}</div><div class="finding-meta"><span>${esc(f.file_path)}</span><span>${fmtDate(f.created_at)}</span>${f.reverted?'<span>REVERTED</span>':''}</div></div>${!f.reverted?`<button class="btn btn-danger btn-small" data-action="revert-fix" data-id="${f.id}">${esc(t('back'))}</button>`:''}</div><p class="details">${esc(f.explanation||f.problem||'')}</p>${f.diff?`<details><summary class="tiny">Diff</summary><pre class="code">${esc(f.diff)}</pre></details>`:''}</article>`).join('') : emptyView(t('empty'), 'Applied AI fixes will be recorded here.')}</section><section class="panel panel-pad" style="margin-top:16px"><div class="section-row"><h2 class="panel-title">All session fixes</h2></div>${state.allFixes?.length?`<div class="table-wrap"><table><thead><tr><th>Project</th><th>File</th><th>Change</th><th>Time</th></tr></thead><tbody>${state.allFixes.map(f=>`<tr><td>${esc(f.project)}</td><td>${esc(f.file_path)}</td><td>${esc(f.title||'Applied fix')}</td><td>${fmtDate(f.created_at)}</td></tr>`).join('')}</tbody></table></div>`:`<p class="tiny muted">No other session fixes.</p>`}</section>`; }
function renderSettings() { 
  const a = state.ai; 
  const currentProvider = a?.preference?.provider || 'openai';
  const currentModel = a?.preference?.model || 'gemini-3.5-flash-lite';
  const modelsMap = {
    openai: [
      { id: 'gemini-3.5-flash-lite', name: 'Google Gemini 3.5 Flash-Lite (Recommended · Fast, Free & Stable)' },
      { id: 'gemini-3.5-flash', name: 'Google Gemini 3.5 Flash (Balanced)' },
      { id: 'gemini-3.8-flash', name: 'Google Gemini 3.8 Flash (High Reasoning)' },
      { id: 'gpt-4o-mini', name: 'OpenAI GPT-4o Mini' }
    ],
    local: [
      { id: 'ml-engine-v1', name: 'Local AI Engine (TF-IDF + PageRank + Monte Carlo · Offline)' }
    ]
  };
  const activeModels = modelsMap[currentProvider] || modelsMap.openai;

  return `<div class="page-head"><div><div class="eyebrow">SYSTEM / OPERATOR</div><h1 class="page-title">${esc(t('settings'))}</h1><p class="page-subtitle">Configure working AI engines and interface preferences. Secrets stay securely on the server.</p></div></div><div class="settings-grid"><aside class="panel panel-pad"><div class="panel-kicker">PREFERENCES</div><h2 class="panel-title" style="margin-top:10px">AI Engine</h2><p class="tiny muted">Choose between Google Gemini Live Cloud API or the offline Local AI Engine.</p><hr style="border:0;border-top:1px solid var(--line);margin:18px 0"/><div class="panel-kicker">INTERFACE</div><p class="tiny muted">Choose English, Arabic, French, or Spanish with the language menu in the top bar.</p><div class="field" style="margin-top:18px"><label><input type="checkbox" data-auto-rescan ${localStorage.getItem('oracle.autoRescan')==='true'?'checked':''}/> Automatically re-run analysis after applying a fix</label></div><div class="panel-kicker" style="margin-top:18px">DATABASE</div><p class="tiny muted">SQLite local or Supabase PostgreSQL cloud sync enabled.</p></aside><section class="panel panel-pad"><div class="section-row"><div><div class="panel-kicker">ACTIVE AI ENGINE</div><h2 class="panel-title">Provider &amp; Model Selection</h2></div><span class="badge success">● Live &amp; Working</span></div>${a ? `<form data-form="settings"><div class="field"><label for="provider">${esc(t('provider'))}</label><select class="select" id="provider" name="provider"><option value="openai" ${currentProvider==='openai'?'selected':''}>Google Gemini (Cloud Live API · Active)</option><option value="local" ${currentProvider==='local'?'selected':''}>Local AI Engine (Offline ML/OR · 100% Working)</option></select></div><div class="field"><label for="model">${esc(t('model'))}</label><select class="select" id="model" name="model">${activeModels.map(m=>`<option value="${m.id}" ${currentModel===m.id?'selected':''}>${esc(m.name)}</option>`).join('')}</select></div><div class="field"><label for="language">${esc(t('language'))}</label><select class="select" data-lang>${Object.entries(LANGS).map(([k,v])=>`<option value="${k}" ${state.lang===k?'selected':''}>${v}</option>`).join('')}</select></div><div class="toolbar"><button class="btn btn-primary" type="submit">${esc(t('save'))}</button><button class="btn btn-secondary" type="button" data-action="test-ai">Test connection</button></div></form><div class="alert info" style="margin-top:17px">${esc(a.data_sent || 'Prompts are redacted and sent server-side. Provider keys are never shown in the browser.')}</div>` : loadingView()}</section></div>`; 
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
  if (key === 'improvements') return renderShell(renderImprovements(),'improvements');
  if (key === 'scenarios') { state.scenarios=await safeLoad(()=>api.get(`/projects/${state.projectId}/scenarios`),[]); return renderShell(renderScenarios(),'scenarios'); }
  if (key === 'requirements') { const [requirements,trace]=await Promise.all([safeLoad(()=>api.get(`/projects/${state.projectId}/requirements`),[]),safeLoad(()=>api.get(`/projects/${state.projectId}/traceability`),[])]);state.requirements=requirements;state.traceability=Array.isArray(trace)?trace:(trace?.rows||[]); return renderShell(renderRequirements(),'requirements'); }
  if (key === 'tests') { state.testPlan=await safeLoad(()=>api.get(`/projects/${state.projectId}/test-plan`)); state.testRuns=await safeLoad(()=>api.get(`/projects/${state.projectId}/test-runs`),[]); syncTestPolling(); return renderShell(renderTests(),'tests'); }
  if (key === 'graph') { state.graph=await safeLoad(()=>api.get(`/projects/${state.projectId}/graph`),null); return renderShell(renderGraph(),'graph'); }
  if (key === 'charts') { state.dashboard=await safeLoad(()=>api.get(`/projects/${state.projectId}/dashboard`)); return renderShell(renderCharts(),'charts'); }
  if (key === 'history') { state.fixes=await safeLoad(()=>api.get(`/projects/${state.projectId}/fixes`),[]); const since=sessionStorage.getItem('oracle.sessionStart'); state.allFixes=await safeLoad(()=>api.get(`/fixes/mine${since?`?since=${encodeURIComponent(since)}`:''}`),[]); return renderShell(renderHistory(),'history'); }
  if (key === 'settings') { state.ai=await safeLoad(()=>api.get('/settings/ai')); return renderShell(renderSettings(),'settings'); }
  return renderShell(renderDashboard(),'');
}

let renderToken=0;
function syncTestPolling(){const needsPolling=path()==='/app/tests'&&state.testRuns.some(r=>['queued','running'].includes(r.status));if(!needsPolling){if(testPoll){clearInterval(testPoll);testPoll=null;}return;}if(testPoll)return;testPoll=setInterval(async()=>{if(path()!=='/app/tests'||!state.projectId)return;try{const runs=await api.get(`/projects/${state.projectId}/test-runs`);if(JSON.stringify(runs)!==JSON.stringify(state.testRuns)){state.testRuns=runs;render();}}catch(e){state.error=e.message;render();}},3000);}
async function render() { const token=++renderToken; document.documentElement.lang=state.lang; document.documentElement.dir=state.lang==='ar'?'rtl':'ltr'; document.body.classList.toggle('rtl',state.lang==='ar'); const html=await viewFor(path()); if(token===renderToken) { document.querySelector('#app').innerHTML=html; if(path()==='/app/graph') requestAnimationFrame(drawGraph); } bind(); syncTestPolling(); }
function navigate(url) { history.pushState({},'',url); state.project = null; render(); window.scrollTo({top:0,behavior:'smooth'}); }

async function onAuth(form) { const data=Object.fromEntries(new FormData(form)); const error=document.querySelector('#form-error'); const button=form.querySelector('button[type=submit]'); button.disabled=true; button.innerHTML=loadingView('Connecting…'); try { const r=path()==='/signup'?await api.post('/auth/signup',data):await api.post('/auth/login',{email:data.email,password:data.password}); setToken(r.access_token); sessionStorage.setItem('oracle.sessionStart',new Date().toISOString()); state.user=r.user; state.projects=await api.get('/projects/'); state.projectId=state.projects[0]?.id||null; if(state.projectId) sessionStorage.setItem('oracle.project',String(state.projectId)); navigate('/app'); } catch(e) { error.innerHTML=`<div class="alert">${esc(e.message)}</div>`; button.disabled=false; button.innerHTML=icon('arrow')+esc(path()==='/signup'?t('signUp'):t('signIn')); } }
async function runAnalysis() { if(!state.projectId) return; setLoading(true); try { const job=await api.post(`/projects/${state.projectId}/analyses`); state.analysis=job; toast('Analysis complete'); } catch(e) { state.error=e.message; toast(e.message,'error'); } finally { setLoading(false); render(); } }
function createProject() { openModal(t('createProject'),`<form data-form="project"><div class="field"><label for="project-name">${esc(t('title'))}</label><input class="input" id="project-name" name="name" maxlength="120" required /></div><div class="field"><label for="project-description">${esc(t('description'))}</label><textarea class="textarea" id="project-description" name="description" maxlength="2000"></textarea></div><div class="field"><label for="project-url">Public HTTPS Git URL <span class="muted">(optional)</span></label><input class="input" id="project-url" name="repository_url" type="url" placeholder="https://github.com/owner/repository" /></div><div class="field"><label for="project-branch">Branch <span class="muted">(optional)</span></label><input class="input" id="project-branch" name="branch" placeholder="main" /></div><p class="tiny muted">Public HTTPS repositories from supported hosts only. You can also upload a ZIP after creating the project.</p><div class="toolbar"><button class="btn btn-primary">${esc(t('create'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error></div></form>`); }
async function uploadProject(id,file) { try { const p=await api.upload(`/projects/${id}/upload`,file); state.projects=state.projects.map((x)=>x.id===id?p:x); state.projectId=id; toast('Repository uploaded'); render(); } catch(e){toast(e.message,'error');} }
async function deleteProject(id) { if(!confirm('Delete this project and its repository?')) return; try { await api.del(`/projects/${id}`); state.projects=state.projects.filter((p)=>p.id!==id); state.projectId=state.projects[0]?.id||null; if(state.projectId) sessionStorage.setItem('oracle.project',String(state.projectId)); else sessionStorage.removeItem('oracle.project'); toast('Project deleted'); render(); } catch(e){toast(e.message,'error');} }
async function generateFix(jobId,index) { try { const result=await api.post(`/projects/${state.projectId}/analyses/${jobId}/fix/${index}`); pendingFix={jobId,index,result}; openModal('Fix preview',`<p class="details">${esc(result.explanation||'Review the proposed content before applying it.')}</p><div class="toolbar" style="margin-bottom:12px"><span class="pill">${esc(result.source||'provider')}</span><span class="pill">${Math.round((result.confidence||0)*100)}% confidence</span></div><pre class="code">${esc(result.diff||result.fixed_content)}</pre><div class="toolbar" style="margin-top:16px"><button class="btn btn-primary" data-action="apply-fix">${esc(t('apply'))}</button><button class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div>`); } catch(e){toast(e.message,'error');} }
async function applyFix() { if(!pendingFix)return;const {jobId,index,result}=pendingFix;try { await api.post(`/projects/${state.projectId}/analyses/${jobId}/apply-fix/${index}`,{fixed_content:result.fixed_content,explanation:result.explanation||'',source:result.source||'',diff:result.diff||''}); pendingFix=null;closeModal();toast('Fix applied and recorded');if(localStorage.getItem('oracle.autoRescan')==='true')await runAnalysis();else render(); } catch(e){toast(e.message,'error');} }
async function createScenario(form) { const change=new FormData(form).get('change'); try { const batch=await api.post(`/projects/${state.projectId}/scenarios`,{change_description:change}); state.scenarios=[...(batch.scenarios||[]),...state.scenarios]; toast('Scenarios generated'); render(); } catch(e){toast(e.message,'error');} }
function newRequirement() { openModal(t('newRequirement'),`<form data-form="requirement"><div class="field"><label for="req-title">${esc(t('title'))}</label><input class="input" id="req-title" name="title" minlength="3" maxlength="200" required /></div><div class="field"><label for="req-description">${esc(t('description'))}</label><textarea class="textarea" id="req-description" name="description" minlength="3" maxlength="4000" required></textarea></div><div class="field"><label for="req-criteria">Acceptance criteria</label><textarea class="textarea" id="req-criteria" name="acceptance_criteria" maxlength="4000"></textarea></div><div class="field"><label for="req-priority">${esc(t('priority'))}</label><select class="select" id="req-priority" name="priority"><option>medium</option><option>low</option><option>high</option><option>critical</option></select></div><div class="toolbar"><button class="btn btn-primary">${esc(t('create'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error></div></form>`); }
function addManualTest(id) { openModal('Add test case',`<form data-form="manual-test" data-requirement="${id}"><div class="field"><label>Test title</label><input class="input" name="title" minlength="3" maxlength="200" required /></div><div class="field"><label>Test type</label><select class="select" name="kind"><option>positive</option><option>negative</option><option>boundary</option><option>security</option></select></div><div class="field"><label>Steps</label><textarea class="textarea" name="steps"></textarea></div><div class="field"><label>Expected result</label><textarea class="textarea" name="expected_result"></textarea></div><div class="toolbar"><button class="btn btn-primary">${esc(t('create'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error></div></form>`); }
async function suggestTests(id) { try { await api.post(`/projects/${state.projectId}/requirements/${id}/suggest-tests`); toast('Test suggestions added'); render(); } catch(e){toast(e.message,'error');} }
async function reviewTest(id,status) { try { await api.patch(`/projects/${state.projectId}/test-cases/${id}`,{status}); toast('Test case updated'); render(); } catch(e){toast(e.message,'error');} }
function createTest() { const options=state.testPlan?.detected||[]; if(!options.length) return; openModal(t('runTests'),`<form data-form="create-test"><p class="details">Choose one supported, detected test runner. The run remains pending until you approve it.</p><div class="field"><label>Framework</label><select class="select" name="framework">${options.map(x=>`<option value="${esc(x.framework)}">${esc(x.label)}</option>`).join('')}</select></div><div class="toolbar"><button class="btn btn-primary">${esc(t('create'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error></div></form>`); }
async function approveTest(id) { try { await api.post(`/projects/${state.projectId}/test-runs/${id}/approve`); toast('Test run approved'); render(); } catch(e){toast(e.message,'error');} }
async function cancelTest(id) { try { await api.post(`/projects/${state.projectId}/test-runs/${id}/cancel`); toast('Test run cancelled'); render(); } catch(e){toast(e.message,'error');} }
async function improvements() { const target=document.querySelector('#improvements-result'); if(target) target.innerHTML=loadingView('Generating priorities…'); try { const result=await api.post(`/projects/${state.projectId}/analyses/${state.analysis.id}/improve`); if(target) target.innerHTML=`<div class="panel panel-pad"><div class="section-row"><h2 class="panel-title">Health score</h2><span class="badge info">${esc(result.overall_health_score ?? '—')} / 100</span></div>${(result.recommendations||[]).map((x)=>`<div class="finding"><div class="finding-title">${esc(x.title||x.issue||'Recommendation')}</div><p class="details">${esc(x.impact||x.recommendation||x.description||'')}</p></div>`).join('')||emptyView()}</div>`; } catch(e){if(target) target.innerHTML=errorView(e.message);} }
async function saveSettings(form) { const data=Object.fromEntries(new FormData(form)); try { state.ai=await api.put('/settings/ai',{provider:data.provider,model:data.model||null}); toast('Settings saved'); render(); } catch(e){toast(e.message,'error');} }
async function testAI(){ try { const r=await api.post('/settings/ai/test'); toast(r.message|| (r.ok?'Connection succeeded':'Connection failed'),r.ok?'success':'error'); } catch(e){toast(e.message,'error');} }
async function createDemo(){try{const p=await api.post('/demo/project');state.projects=[p,...state.projects];state.projectId=p.id;sessionStorage.setItem('oracle.project',String(p.id));toast('Demo project created');render();}catch(e){toast(e.message,'error');}}
async function connectGit(form){
  const data=Object.fromEntries(new FormData(form));
  const errBox = form.querySelector('[data-modal-error]');
  const btn = form.querySelector('button[type=submit], button.btn-primary');
  if(btn) { btn.disabled = true; btn.innerHTML = loadingView(t('loading')); }
  if(errBox) errBox.innerHTML = '';
  try{
    const p=await api.post(`/projects/${form.dataset.project||data.project_id}/connect-git`,{url:data.repository_url,branch:data.branch||null});
    state.projects=state.projects.map(x=>x.id===p.id?p:x);
    state.projectId=p.id;
    sessionStorage.setItem('oracle.project',String(p.id));
    closeModal();
    toast(state.lang==='ar'?'تم استيراد المستودع بنجاح':'Repository imported');
    render();
  }catch(e){
    if(btn) { btn.disabled = false; btn.innerHTML = esc(t('importGit')); }
    if(errBox) errBox.innerHTML=`<div class="alert">${esc(e.message)}</div>`;
  }
}
function openGitModal(id){
  openModal(t('importGit'),`<form data-form="connect-git" data-project="${id}"><div class="field"><label for="git-url">Public HTTPS Git URL</label><input class="input" id="git-url" name="repository_url" type="url" placeholder="https://github.com/owner/repository" required /></div><div class="field"><label for="git-branch">Branch (optional)</label><input class="input" id="git-branch" name="branch" placeholder="main" /></div><div class="toolbar"><button class="btn btn-primary" type="submit">${esc(t('importGit'))}</button><button type="button" class="btn btn-ghost" data-action="close-modal">${esc(t('cancel'))}</button></div><div data-modal-error style="margin-top:12px"></div></form>`);
}
async function submitProject(form){
  const data=Object.fromEntries(new FormData(form));
  const errBox = form.querySelector('[data-modal-error]');
  const btn = form.querySelector('button[type=submit], button.btn-primary');
  if(btn) { btn.disabled = true; btn.innerHTML = loadingView(t('loading')); }
  if(errBox) errBox.innerHTML = '';
  try{
    let project=await api.post('/projects/',{
      name: data.name,
      description: data.description || null,
      repository_url: data.repository_url || null,
      branch: data.branch || null
    });
    state.projects=[project,...state.projects];
    state.projectId=project.id;
    sessionStorage.setItem('oracle.project',String(project.id));
    closeModal();
    toast(project.repository_path ? (state.lang==='ar'?'تم إنشاء المشروع واستيراد الكود':'Project created and repository imported') : (state.lang==='ar'?'تم إنشاء المشروع':'Project created'));
    render();
  }catch(e){
    if(btn) { btn.disabled = false; btn.innerHTML = esc(t('create')); }
    if(errBox) errBox.innerHTML=`<div class="alert">${esc(e.message)}</div>`;
  }
}
async function submitRequirement(form){const data=Object.fromEntries(new FormData(form));try{await api.post(`/projects/${state.projectId}/requirements`,{title:data.title,description:data.description,acceptance_criteria:data.acceptance_criteria||null,priority:data.priority});closeModal();toast('Requirement created');render();}catch(e){form.querySelector('[data-modal-error]').innerHTML=`<div class="alert">${esc(e.message)}</div>`;}}
async function submitManualTest(form){const data=Object.fromEntries(new FormData(form));try{await api.post(`/projects/${state.projectId}/requirements/${form.dataset.requirement}/tests`,data);closeModal();toast('Test case created');render();}catch(e){form.querySelector('[data-modal-error]').innerHTML=`<div class="alert">${esc(e.message)}</div>`;}}
async function submitCreateTest(form){const data=Object.fromEntries(new FormData(form));try{await api.post(`/projects/${state.projectId}/test-runs`,{framework:data.framework});closeModal();toast('Test run created for approval');render();}catch(e){form.querySelector('[data-modal-error]').innerHTML=`<div class="alert">${esc(e.message)}</div>`;}}
async function submitLinkTest(form){const linked_test_id=new FormData(form).get('linked_test_id');try{await api.patch(`/projects/${state.projectId}/test-cases/${form.dataset.id}`,{linked_test_id});toast('Test link saved');render();}catch(e){toast(e.message,'error');}}
async function deleteScenario(batch){try{await api.del(`/projects/${state.projectId}/scenarios/${encodeURIComponent(batch)}`);toast('Scenario batch deleted');render();}catch(e){toast(e.message,'error');}}
async function deleteTestCase(id){if(!confirm('Delete this test case?'))return;try{await api.del(`/projects/${state.projectId}/test-cases/${id}`);toast('Test case deleted');render();}catch(e){toast(e.message,'error');}}
async function browseFiles(id){try{const files=await api.get(`/projects/${id}/files`);openModal('Repository files',files.length?`<div class="table-wrap"><table><thead><tr><th>Path</th><th>Size</th></tr></thead><tbody>${files.map(f=>`<tr><td class="mono">${esc(f.path)}</td><td>${Math.round(f.size/1024)} KB</td></tr>`).join('')}</tbody></table></div>`:emptyView('No files','Upload a ZIP or connect a repository first.'));}catch(e){toast(e.message,'error');}}

let modalReturnFocus = null;
function bindModal(){const root=document.querySelector('#modal-root');root.querySelectorAll('[data-action="close-modal"]').forEach(el=>el.addEventListener('click',closeModal));root.querySelector('[data-action="apply-fix"]')?.addEventListener('click',applyFix);root.querySelector('.modal-backdrop')?.addEventListener('click',e=>{if(e.target===e.currentTarget)closeModal();});root.querySelector('[data-form="project"]')?.addEventListener('submit',e=>{e.preventDefault();submitProject(e.currentTarget);});root.querySelector('[data-form="connect-git"]')?.addEventListener('submit',e=>{e.preventDefault();connectGit(e.currentTarget);});root.querySelector('[data-form="requirement"]')?.addEventListener('submit',e=>{e.preventDefault();submitRequirement(e.currentTarget);});root.querySelector('[data-form="manual-test"]')?.addEventListener('submit',e=>{e.preventDefault();submitManualTest(e.currentTarget);});root.querySelector('[data-form="create-test"]')?.addEventListener('submit',e=>{e.preventDefault();submitCreateTest(e.currentTarget);});}
function openModal(title,body){modalReturnFocus=document.activeElement;document.querySelector('#modal-root').innerHTML=`<div class="modal-backdrop"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="modal-title" tabindex="-1"><header class="modal-head"><h2 id="modal-title" class="panel-title">${esc(title)}</h2><button class="icon-btn" data-action="close-modal" aria-label="${esc(t('close'))}">${icon('close')}</button></header><div class="modal-body">${body}</div></section></div>`;bindModal();document.querySelector('#modal-root input, #modal-root button, #modal-root select, #modal-root textarea')?.focus();document.querySelector('#modal-root .modal')?.addEventListener('keydown',e=>{if(e.key==='Escape'){e.preventDefault();closeModal();return;}if(e.key!=='Tab')return;const dialog=e.currentTarget;const items=[...dialog.querySelectorAll('a[href],button:not(:disabled),input:not(:disabled),select:not(:disabled),textarea:not(:disabled),[tabindex]:not([tabindex="-1"])')].filter(x=>x.offsetParent!==null);if(!items.length){e.preventDefault();dialog.focus();return;}const first=items[0],last=items[items.length-1];if(e.shiftKey&&document.activeElement===first){e.preventDefault();last.focus();}else if(!e.shiftKey&&document.activeElement===last){e.preventDefault();first.focus();}});}
function closeModal(){document.querySelector('#modal-root').innerHTML='';if(modalReturnFocus?.isConnected)modalReturnFocus.focus();modalReturnFocus=null;}

function drawGraph(){ 
  const canvas=document.querySelector('#graph-canvas'); 
  if(!canvas) return; 
  const ctx=canvas.getContext('2d'); 
  const nodes=state.graph?.nodes||[]; 
  const edges=state.graph?.edges||[]; 
  const w=canvas.width=canvas.clientWidth*devicePixelRatio||900; 
  const h=canvas.height=canvas.clientHeight*devicePixelRatio||520; 
  ctx.scale(devicePixelRatio,devicePixelRatio); 
  const cw=canvas.clientWidth,ch=canvas.clientHeight; 
  
  if (!nodes.length) {
    ctx.clearRect(0,0,cw,ch);
    ctx.fillStyle='#8b9ab2';
    ctx.font='13px DM Sans';
    ctx.textAlign='center';
    ctx.fillText('No graph nodes available. Run analysis first.', cw/2, ch/2);
    return;
  }

  // Circular / Radial Constellation Layout
  const centerX = cw / 2;
  const centerY = ch / 2;
  const radius = Math.min(centerX, centerY) * 0.72;
  const positions=new Map();

  nodes.forEach((n, i) => {
    // If only 1 node, center it
    if (nodes.length === 1) {
      positions.set(n.id, { x: centerX, y: centerY });
    } else {
      const angle = (i / nodes.length) * (Math.PI * 2) - Math.PI / 2;
      const r = nodes.length > 8 && i % 2 === 1 ? radius * 0.58 : radius;
      positions.set(n.id, {
        x: centerX + Math.cos(angle) * r,
        y: centerY + Math.sin(angle) * r
      });
    }
  });

  ctx.clearRect(0,0,cw,ch); 

  // Draw Edges with curved Bezier gradients
  edges.forEach((e) => {
    const a = positions.get(e.source);
    const b = positions.get(e.target);
    if (!a || !b) return;

    const grad = ctx.createLinearGradient(a.x, a.y, b.x, b.y);
    grad.addColorStop(0, 'rgba(109, 229, 237, 0.45)');
    grad.addColorStop(1, 'rgba(168, 139, 255, 0.45)');

    ctx.beginPath();
    ctx.strokeStyle = grad;
    ctx.lineWidth = 1.6;

    // Curved edge towards center
    const midX = (a.x + b.x) / 2 + (centerX - (a.x + b.x) / 2) * 0.25;
    const midY = (a.y + b.y) / 2 + (centerY - (a.y + b.y) / 2) * 0.25;
    ctx.quadraticCurveTo(midX, midY, b.x, b.y);
    ctx.stroke();

    // Arrowhead / Signal flow dot
    ctx.beginPath();
    ctx.arc(midX, midY, 2.5, 0, Math.PI * 2);
    ctx.fillStyle = '#6de5ed';
    ctx.fill();
  });

  // Draw Nodes with luminous halo
  nodes.forEach((n) => {
    const p = positions.get(n.id);
    if (!p) return;
    const isExt = n.type === 'external';

    // Outer glow halo
    ctx.beginPath();
    ctx.arc(p.x, p.y, 14, 0, Math.PI * 2);
    ctx.fillStyle = isExt ? 'rgba(168, 139, 255, 0.15)' : 'rgba(109, 229, 237, 0.18)';
    ctx.fill();

    // Node core
    ctx.beginPath();
    ctx.fillStyle = isExt ? '#a88bff' : '#6de5ed';
    ctx.shadowBlur = 18;
    ctx.shadowColor = ctx.fillStyle;
    ctx.arc(p.x, p.y, 8, 0, Math.PI * 2);
    ctx.fill();
    ctx.shadowBlur = 0;

    // Node Label
    ctx.fillStyle = '#ffffff';
    ctx.font = '600 11px DM Mono';
    ctx.textAlign = p.x > centerX ? 'left' : 'right';
    const offsetX = p.x > centerX ? 15 : -15;
    ctx.fillText(n.label.slice(0, 24), p.x + offsetX, p.y + 4);
  }); 

  canvas.onclick = (event) => {
    const rect = canvas.getBoundingClientRect();
    const x = event.clientX - rect.left;
    const y = event.clientY - rect.top;
    const hit = nodes.find((n) => {
      const p = positions.get(n.id);
      return p && Math.hypot(p.x - x, p.y - y) < 22;
    });
    if (hit) selectGraphNode(hit);
  };
}
async function selectGraphNode(node){const detail=document.querySelector('#graph-detail');if(!detail)return;detail.innerHTML=loadingView();try{const r=await api.get(`/projects/${state.projectId}/impact?path=${encodeURIComponent(node.id)}`);detail.innerHTML=`<div class="panel-kicker">SELECTED NODE</div><h2 class="panel-title" style="margin:10px 0">${esc(node.label)}</h2><p class="tiny muted">${esc(r.note||'')}</p><div class="score"><span>Fan in</span><strong>${node.fan_in||0}</strong></div><div class="score"><span>Fan out</span><strong>${node.fan_out||0}</strong></div><h3 class="panel-title" style="margin-top:18px">Affected files</h3>${(r.affected||[]).map((x)=>`<p class="tiny mono">${esc(x)}</p>`).join('')||'<p class="tiny muted">None</p>'}`;}catch(e){detail.innerHTML=errorView(e.message);}}

function bind(){
  // Dynamic model updater on provider select
  document.querySelector('#provider')?.addEventListener('change', (e) => {
    const prov = e.target.value;
    const modelSel = document.querySelector('#model');
    const models = {
      openai: [
        { id: 'gemini-3.5-flash-lite', name: 'Google Gemini 3.5 Flash-Lite (Recommended · Fast, Free & Stable)' },
        { id: 'gemini-3.5-flash', name: 'Google Gemini 3.5 Flash (Balanced)' },
        { id: 'gemini-3.8-flash', name: 'Google Gemini 3.8 Flash (High Reasoning)' },
        { id: 'gpt-4o-mini', name: 'OpenAI GPT-4o Mini' }
      ],
      local: [
        { id: 'ml-engine-v1', name: 'Local AI Engine (TF-IDF + PageRank + Monte Carlo · Offline)' }
      ]
    };
    if (modelSel && models[prov]) {
      modelSel.innerHTML = models[prov].map(m => `<option value="${m.id}">${esc(m.name)}</option>`).join('');
    }
  });

  document.querySelectorAll('[data-lang]').forEach((el)=>el.addEventListener('change',(e)=>setLang(e.target.value)));
  document.querySelector('[data-project]')?.addEventListener('change',(e)=>{state.projectId=Number(e.target.value);sessionStorage.setItem('oracle.project',String(state.projectId));state.project=null;navigate('/app');});
  document.querySelectorAll('a[href^="/"]').forEach((a)=>a.addEventListener('click',(e)=>{const href=a.getAttribute('href');if(href?.startsWith('/')&&!href.startsWith('//')){e.preventDefault();navigate(href);}}));
  document.querySelectorAll('[data-action]').forEach((el)=>el.addEventListener('click',async(e)=>{const action=el.dataset.action;if(action==='toggle-nav')document.querySelector('#sidebar')?.classList.toggle('open');if(action==='signout'){if(confirm(t('signoutConfirm'))){setToken(null);state.user=null;state.authUnavailable=false;sessionStorage.removeItem('oracle.project');navigate('/signed-out');}}if(action==='run-analysis')runAnalysis();if(action==='new-project')createProject();if(action==='create-demo')createDemo();if(action==='delete-project')deleteProject(Number(el.dataset.id));if(action==='browse-files')browseFiles(Number(el.dataset.id));if(action==='connect-git')openGitModal(Number(el.dataset.id));if(action==='select-project'){state.projectId=Number(el.dataset.id);sessionStorage.setItem('oracle.project',String(state.projectId));navigate('/app');}if(action==='generate-fix')generateFix(Number(el.dataset.job),Number(el.dataset.index));if(action==='apply-fix')applyFix();if(action==='close-modal')closeModal();if(action==='modal-backdrop'&&e.target===el)closeModal();if(action==='new-requirement')newRequirement();if(action==='add-test')addManualTest(Number(el.dataset.id));if(action==='suggest-tests')suggestTests(Number(el.dataset.id));if(action==='review-test')reviewTest(Number(el.dataset.id),el.dataset.status);if(action==='delete-test-case')deleteTestCase(Number(el.dataset.id));if(action==='delete-scenario')deleteScenario(el.dataset.id);if(action==='create-test')createTest();if(action==='approve-test')approveTest(Number(el.dataset.id));if(action==='cancel-test')cancelTest(Number(el.dataset.id));if(action==='improvements')improvements();if(action==='test-ai')testAI();if(action==='load-tests')render();if(action==='load-graph'){state.graph=await safeLoad(()=>api.get(`/projects/${state.projectId}/graph`));render();}if(action==='refresh-dashboard'){state.dashboard=await safeLoad(()=>api.get(`/projects/${state.projectId}/dashboard`));render();}if(action==='reload'){if(getToken()&&!state.user)await loadUser();render();}if(action==='revert-fix'){if(confirm('Restore the original file?')){try{await api.post(`/projects/${state.projectId}/fixes/${el.dataset.id}/revert`);toast('Fix reverted');render();}catch(err){toast(err.message,'error');}}}}));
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
  document.querySelector('[data-filter]')?.addEventListener('change',(e)=>{state.filter=e.target.value;updateFindingList();});
  document.querySelector('[data-search]')?.addEventListener('input',(e)=>{state.search=e.target.value;updateFindingList();});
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
