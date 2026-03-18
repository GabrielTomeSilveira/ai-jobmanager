const API_URL = "http://127.0.0.1:8000/analyze";
const STATE_KEY = 'ai_job_assistant_state';

// Estados possíveis
const STATES = {
    IDLE: 'idle',
    CHECKING: 'checking',
    EXTRACTING: 'extracting',
    ANALYZING: 'analyzing',
    COMPLETE: 'complete',
    ERROR: 'error'
};

// Carrega estado ao abrir
document.addEventListener('DOMContentLoaded', async () => {
    console.log("🔄 Popup aberto, restaurando estado...");
    await restoreState();
});

// Restaura estado do storage
async function restoreState() {
    try {
        const stored = await browser.storage.local.get(STATE_KEY);
        const state = stored[STATE_KEY];
        
        console.log("📦 Estado armazenado:", state?.status);
        
        if (!state) {
            console.log("⚠️ Nenhum estado, resetando UI");
            resetUI();
            return;
        }
        
        const btn = document.getElementById('analyzeBtn');
        const loading = document.getElementById('loading');
        const resultDiv = document.getElementById('result');
        
        switch (state.status) {
            case STATES.CHECKING:
            case STATES.EXTRACTING:
            case STATES.ANALYZING:
                btn.disabled = true;
                btn.textContent = "Processando...";
                loading.style.display = 'block';
                resultDiv.innerHTML = '';
                break;
                
            case STATES.COMPLETE:
                console.log("✅ Estado completo, renderizando resultado");
                btn.style.display = 'none';
                loading.style.display = 'none';
                renderResult(state.result, state.jobData);
                break;
                
            case STATES.ERROR:
                btn.disabled = false;
                btn.textContent = "Analisar Vaga";
                loading.style.display = 'none';
                resultDiv.innerHTML = `<p class="error">❌ ${state.error}</p>`;
                break;
                
            default:
                resetUI();
        }
    } catch (e) {
        console.error("❌ Erro ao restaurar estado:", e);
        resetUI();
    }
}

// Salva estado no storage
async function saveState(status, data = {}) {
    const state = {
        status,
        timestamp: new Date().toISOString(),
        ...data
    };
    await browser.storage.local.set({ [STATE_KEY]: state });
    console.log("💾 Estado salvo:", status);
}

// Limpa estado
async function clearState() {
    await browser.storage.local.remove(STATE_KEY);
    console.log("️ Estado limpo");
}

document.getElementById('analyzeBtn').addEventListener('click', async () => {
    const btn = document.getElementById('analyzeBtn');
    const loading = document.getElementById('loading');
    const resultDiv = document.getElementById('result');
    
    if (btn.disabled) {
        console.log("⚠️ Botão desabilitado, ignorando clique");
        return;
    }
    
    console.log("🚀 Iniciando análise...");
    
    try {
        // === FASE 1: CHECKING ===
        await saveState(STATES.CHECKING);
        btn.disabled = true;
        btn.textContent = "Verificando...";
        loading.style.display = 'block';
        loading.innerHTML = `
            <div class="spinner"></div>
            <div style="font-weight: 600; font-size: 14px;">Verificando backend...</div>
            <div style="font-size: 11px; color: #999; margin-top: 8px;">Isso pode levar 30-60 segundos</div>
        `;
        resultDiv.innerHTML = '';
        
        const healthCheck = await fetch('http://127.0.0.1:8000/health', {
            method: 'GET',
            headers: { 'Accept': 'application/json' },
            timeout: 5000
        });
        
        if (!healthCheck.ok) {
            throw new Error(`Backend indisponível (status: ${healthCheck.status})`);
        }
        console.log("✅ Backend OK");

        // === FASE 2: EXTRACTING ===
        await saveState(STATES.EXTRACTING);
        loading.innerHTML = `
            <div class="spinner"></div>
            <div style="font-weight: 600; font-size: 14px;">Extraindo dados da vaga...</div>
            <div style="font-size: 11px; color: #999; margin-top: 8px;">Isso pode levar 30-60 segundos</div>
        `;
        
        const tabs = await browser.tabs.query({active: true, currentWindow: true});
        
        if (!tabs || tabs.length === 0) {
            throw new Error("Nenhuma aba ativa encontrada");
        }

        const currentTab = tabs[0];
        console.log("📑 URL atual:", currentTab.url);

        if (!currentTab.url || !currentTab.url.includes('linkedin.com/jobs')) {
            throw new Error("⚠️ Você precisa estar em uma página do LinkedIn Jobs!");
        }
        
        console.log("📡 Enviando mensagem para content script...");
        let response;
        try {
            response = await browser.tabs.sendMessage(currentTab.id, {action: "getData"});
        } catch (e) {
            throw new Error("Content script não respondeu. Recarregue a página (F5).");
        }
        
        console.log("📥 Resposta do content script:", response);

        if (!response || !response.success) {
            throw new Error(response?.error || "Falha ao extrair dados da página");
        }

        const jobData = response.data;
        console.log("📋 Dados extraídos:", jobData);
        
        if (!jobData.description || jobData.description.length < 200) {
            throw new Error(`Descrição muito curta (${jobData.description?.length || 0} caracteres). Role a página até carregar "Sobre a vaga".`);
        }

        // === FASE 3: ANALYZING ===
        await saveState(STATES.ANALYZING, { jobData });
        loading.innerHTML = `
            <div class="spinner"></div>
            <div style="font-weight: 600; font-size: 14px;">Analisando com IA...</div>
            <div style="font-size: 11px; color: #999; margin-top: 8px;">Isso pode levar 30-60 segundos</div>
        `;
        
        console.log("📤 Enviando para API...");

        const apiResponse = await fetch(API_URL, {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify(jobData)
        });
        
        if (!apiResponse.ok) {
            const error = await apiResponse.json().catch(() => ({ detail: "Erro desconhecido" }));
            throw new Error(error.detail || `API retornou status ${apiResponse.status}`);
        }
        
        const data = await apiResponse.json();
        console.log("✅ Resposta da API:", data);
        
        // === FASE 4: COMPLETE ===
        console.log(" Análise completa, salvando estado...");
        await saveState(STATES.COMPLETE, { jobData, result: data });
        
        await browser.storage.local.set({
            lastAnalysis: {
                date: new Date().toISOString(),
                jobData: jobData,
                result: data
            }
        });
        
        console.log("📊 Renderizando resultado...");
        renderResult(data, jobData);
        
    } catch (error) {
        console.error("❌ Erro completo:", error);
        
        await saveState(STATES.ERROR, { error: error.message });
        
        resultDiv.innerHTML = `
            <p class="error">❌ ${error.message}</p>
            <div class="help-box">
                <strong>🔧 Passos para resolver:</strong><br><br>
                1. ✅ Backend está rodando<br>
                2. 🔄 <strong>Recarregue a página (F5)</strong><br>
                3. 📜 <strong>Role a página</strong> até carregar "Sobre a vaga"<br>
                4. 📋 <strong>Clique em uma vaga específica</strong> (URL deve ter /jobs/view/)<br>
                5. 🧩 Recarregue a extensão em <code>about:debugging</code>
            </div>
            <button class="new-analysis-btn" onclick="resetUI()">🔄 Tentar Novamente</button>
        `;
    } finally {
        btn.disabled = false;
        btn.textContent = "Analisar Vaga";
        loading.style.display = 'none';
    }
});

function renderResult(data, jobData) {
    console.log("📊 Renderizando resultado:", data);
    
    const resultDiv = document.getElementById('result');
    const btn = document.getElementById('analyzeBtn');
    
    btn.style.display = 'none';
    
    const scoreClass = data.score >= 80 ? 'high' : data.score >= 60 ? 'medium' : 'low';
    
    resultDiv.innerHTML = `
        <div class="job-info">
            <strong>📌 ${jobData.title}</strong><br>
            <strong>🏢 ${jobData.company}</strong>
        </div>
        
        <div class="section">
            <h4>📊 Compatibilidade</h4>
            <p class="score ${scoreClass}">${data.score}%</p>
            <p>${data.analysis}</p>
            <p><strong>🎯 Recomendação:</strong> ${data.recommendation}</p>
        </div>
        
        ${data.draft && !data.draft.includes('Erro') ? `
        <div class="section">
            <h4>✉️ Carta de Apresentação</h4>
            <p style="white-space: pre-wrap; max-height: 200px; overflow-y: auto; font-size: 12px;">${data.draft}</p>
            <button class="copy-btn" onclick="copyDraft()">📋 Copiar Carta</button>
        </div>
        ` : '<p class="error">Score baixo ou erro - carta não gerada</p>'}
        
        <button class="new-analysis-btn" onclick="resetUI()">🔄 Nova Análise</button>
    `;
    
    console.log("✅ Resultado renderizado!");
}

// Funções globais
window.copyDraft = function() {
    const draft = document.querySelector('.section:nth-child(3) p')?.innerText;
    if (draft) {
        navigator.clipboard.writeText(draft);
        alert("✅ Carta copiada!");
    }
};

window.newAnalysis = function() {
    resetUI();
};

window.resetUI = async function() {
    await clearState();
    
    const btn = document.getElementById('analyzeBtn');
    const loading = document.getElementById('loading');
    const resultDiv = document.getElementById('result');
    
    btn.style.display = 'block';
    btn.disabled = false;
    btn.textContent = "Analisar Vaga";
    loading.style.display = 'none';
    resultDiv.innerHTML = '';
};