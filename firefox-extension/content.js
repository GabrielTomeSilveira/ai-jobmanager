// AI Job Assistant - Content Script para LinkedIn
// Versão com extração robusta de título e empresa

console.log("🤖 AI Job Assistant - Content script carregado!");

// Aguarda elemento aparecer
function waitForElement(selector, timeout = 5000) {
    return new Promise((resolve) => {
        if (document.querySelector(selector)) {
            return resolve(document.querySelector(selector));
        }
        const observer = new MutationObserver(() => {
            if (document.querySelector(selector)) {
                observer.disconnect();
                resolve(document.querySelector(selector));
            }
        });
        observer.observe(document.body, { childList: true, subtree: true });
        setTimeout(() => {
            observer.disconnect();
            resolve(null);
        }, timeout);
    });
}

// Detecta layout do LinkedIn
function detectLayout() {
    const url = window.location.href;
    if (url.includes('/jobs/view/')) return 'individual';
    if (url.includes('/jobs/collections/')) return 'collection';
    if (url.includes('/jobs/search/')) return 'search';
    return 'unknown';
}

// Extrai do layout INDIVIDUAL (/jobs/view/)
function extractFromIndividualLayout() {
    console.log("🔍 Layout: Individual (/jobs/view/)");
    
    // TÍTULO - Múltiplos seletores em ordem de prioridade
    const titleSelectors = [
        'h1.job-title',
        'h1[data-test="jobs-unified-top-card__job-title"]',
        '[data-test="job-title"]',
        '.top-card-layout__title',
        'h1[class*="job-title"]',
        'h1[class*="top-card"]'
    ];
    
    let title = null;
    for (const selector of titleSelectors) {
        const el = document.querySelector(selector);
        if (el && el.innerText.trim().length > 5) {
            title = el.innerText.trim();
            console.log("✅ Título encontrado:", selector, "->", title.substring(0, 50));
            break;
        }
    }
    
    // EMPRESA - Múltiplos seletores
    const companySelectors = [
        'h4[data-test="jobs-unified-top-card__company-name"] a',
        '[data-test="company-name"]',
        '.company-name',
        '.top-card-layout__second-subtitle a',
        'a[data-organization-link]',
        'h4[class*="company"] a',
        'span[class*="company-name"]'
    ];
    
    let company = null;
    for (const selector of companySelectors) {
        const el = document.querySelector(selector);
        if (el && el.innerText.trim().length > 2) {
            company = el.innerText.trim();
            console.log("✅ Empresa encontrada:", selector, "->", company);
            break;
        }
    }
    
    // DESCRIÇÃO
    let description = null;
    const descSelectors = [
        '.job-details-jobs-unified-top-card__full-description',
        '[data-test="job-description"]',
        '.description__text',
        '.show-more-less-html__markup',
        '.jobs-box__html-content',
        '#job-details'
    ];
    
    for (const selector of descSelectors) {
        const el = document.querySelector(selector);
        if (el && el.innerText.trim().length > 200) {
            description = el.innerText.trim();
            console.log("✅ Descrição encontrada:", selector, `(${description.length} chars)`);
            break;
        }
    }
    
    return { title, company, description };
}

// Extrai do layout COLEÇÃO (/jobs/collections/)
function extractFromCollectionLayout() {
    console.log("🔍 Layout: Coleção (/jobs/collections/)");
    
    // No layout de coleção, os dados estão no painel à DIREITA
    const rightPanel = document.querySelector('div.jobs-search__right-rail, div.job-details-layout__right-rail, div[class*="right-rail"]');
    
    if (!rightPanel) {
        console.log("⚠️ Painel lateral não encontrado");
        return { title: null, company: null, description: null };
    }
    
    // TÍTULO - procura no painel lateral
    const titleSelectors = [
        'h1[class*="job-title"]',
        'h1[data-test="jobs-unified-top-card__job-title"]',
        '[data-test="job-title"]',
        'h1',
        'h2[class*="title"]'
    ];
    
    let title = null;
    for (const selector of titleSelectors) {
        const el = rightPanel.querySelector(selector);
        if (el && el.innerText.trim().length > 5) {
            title = el.innerText.trim();
            console.log("✅ Título encontrado no painel:", selector, "->", title.substring(0, 50));
            break;
        }
    }
    
    // EMPRESA - procura no painel lateral
    const companySelectors = [
        'h4[class*="company"] a',
        '[data-test="company-name"]',
        '.company-name',
        'a[data-organization-link]',
        'h4 a[class*="company"]',
        'span[class*="company"]',
        'div[class*="company"] a'
    ];
    
    let company = null;
    for (const selector of companySelectors) {
        const el = rightPanel.querySelector(selector);
        if (el && el.innerText.trim().length > 2) {
            company = el.innerText.trim();
            console.log("✅ Empresa encontrada no painel:", selector, "->", company);
            break;
        }
    }
    
    // DESCRIÇÃO - procura no painel lateral
    let description = null;
    const descSelectors = [
        '.job-details-jobs-unified-top-card__full-description',
        '[data-test="job-description"]',
        '.description__text',
        '.show-more-less-html__markup',
        'div[class*="description"]',
        'section[class*="job-details"]'
    ];
    
    for (const selector of descSelectors) {
        const el = rightPanel.querySelector(selector);
        if (el && el.innerText.trim().length > 200) {
            description = el.innerText.trim();
            console.log("✅ Descrição encontrada no painel:", selector, `(${description.length} chars)`);
            break;
        }
    }
    
    // FALLBACK: Procura por "Sobre a vaga"
    if (!description || description.length < 200) {
        const headings = rightPanel.querySelectorAll('h3, h4, span[class*="heading"]');
        for (const heading of headings) {
            const text = heading.innerText.toLowerCase();
            if (text.includes('sobre a vaga') || text.includes('about the job') || text.includes('descrição')) {
                let sibling = heading.nextElementSibling;
                let collectedText = '';
                while (sibling && collectedText.length < 3000) {
                    if (sibling.innerText && sibling.innerText.length > 50) {
                        collectedText += sibling.innerText + '\n';
                    }
                    sibling = sibling.nextElementSibling;
                }
                if (collectedText.length > 200) {
                    description = collectedText.trim();
                    console.log("✅ Descrição via fallback:", description.length, "chars");
                    break;
                }
            }
        }
    }
    
    return { title, company, description };
}

// Extrai da lista de vagas (lado esquerdo) - fallback
function extractFromJobList() {
    console.log("🔍 Tentando extrair da lista de vagas (fallback)...");
    
    // Procura vaga selecionada/ativa na lista
    const selectedJob = document.querySelector(
        'li.selected, ' +
        'li[class*="active"], ' +
        '[data-test="job-card-list"] li.active, ' +
        '.job-card-list li.active, ' +
        'article[class*="job-card"]'
    );
    
    if (!selectedJob) {
        console.log("⚠️ Nenhuma vaga selecionada na lista");
        return { title: null, company: null };
    }
    
    const title = selectedJob.querySelector(
        'h3[class*="title"], ' +
        'h4[class*="title"], ' +
        '[class*="job-title"], ' +
        'a[class*="title"]'
    )?.innerText?.trim();
    
    const company = selectedJob.querySelector(
        '[class*="company"], ' +
        'span[class*="subtitle"]'
    )?.innerText?.trim();
    
    if (title) console.log("✅ Título da lista:", title.substring(0, 50));
    if (company) console.log("✅ Empresa da lista:", company);
    
    return { title, company };
}

// Função principal de extração
async function extractJobData() {
    console.log("🚀 Iniciando extração de dados...");
    console.log("📑 URL:", window.location.href);
    
    const layout = detectLayout();
    console.log("📐 Layout detectado:", layout);
    
    // Aguarda conteúdo carregar
    await waitForElement('h1, h2, [data-test*="job"], [class*="job-title"]', 3000);
    await new Promise(resolve => setTimeout(resolve, 2500)); // Delay para LinkedIn carregar
    
    let extraction = { title: null, company: null, description: null };
    
    // Tenta extrair baseado no layout
    if (layout === 'individual') {
        extraction = extractFromIndividualLayout();
    } else if (layout === 'collection') {
        extraction = extractFromCollectionLayout();
    } else {
        // Tenta ambos
        extraction = extractFromIndividualLayout();
        if (!extraction.title || !extraction.company) {
            extraction = extractFromCollectionLayout();
        }
    }
    
    // FALLBACK: Tenta extrair da lista se falhou
    if ((!extraction.title || extraction.title.length < 5) && 
        (!extraction.company || extraction.company.length < 2)) {
        const listData = extractFromJobList();
        if (listData.title && (!extraction.title || extraction.title.length < 5)) {
            extraction.title = listData.title;
        }
        if (listData.company && (!extraction.company || extraction.company.length < 2)) {
            extraction.company = listData.company;
        }
    }
    
    // FALLBACK FINAL: Varredura geral
    if (!extraction.description || extraction.description.length < 200) {
        const allDivs = document.querySelectorAll('div');
        let bestMatch = { text: '', length: 0 };
        
        for (const div of allDivs) {
            const text = div.innerText.trim();
            if (text.length > 500 && text.length < 10000 && 
                (text.toLowerCase().includes('responsabilidade') || 
                 text.toLowerCase().includes('requisito') ||
                 text.toLowerCase().includes('vaga') ||
                 text.toLowerCase().includes('experiência') ||
                 text.toLowerCase().includes('about') ||
                 text.toLowerCase().includes('requirements'))) {
                if (text.length > bestMatch.length) {
                    bestMatch = { text, length: text.length };
                }
            }
        }
        
        if (bestMatch.length > 500) {
            extraction.description = bestMatch.text;
            console.log("✅ Descrição via varredura:", bestMatch.length, "chars");
        }
    }
    
    // Valores finais com fallbacks
    const jobData = {
        title: extraction.title || document.title.split('|')[0].trim() || "Título não encontrado",
        company: extraction.company || "Empresa não encontrada",
        description: extraction.description || "Descrição não encontrada",
        url: window.location.href,
        layout: layout
    };
    
    // Log COMPLETO para debug
    console.log("=" .repeat(70));
    console.log("📋 RESULTADO FINAL DA EXTRAÇÃO:");
    console.log("  Layout:", jobData.layout);
    console.log("  Título:", jobData.title);
    console.log("  Empresa:", jobData.company);
    console.log("  Descrição:", jobData.description.length, "caracteres");
    console.log("  URL:", jobData.url.substring(0, 80) + "...");
    console.log("=" .repeat(70));
    
    return jobData;
}

// Verifica se é página de vagas
function isValidJobPage() {
    return window.location.href.includes('linkedin.com/jobs');
}

// Escuta mensagens do popup
browser.runtime.onMessage.addListener((request, sender, sendResponse) => {
    console.log("📩 Mensagem recebida:", request);
    
    if (request.action === "getData") {
        extractJobData()
            .then(data => {
                console.log("📤 Enviando para popup:", {
                    success: data.description?.length >= 200,
                    title: data.title,
                    company: data.company,
                    descriptionLength: data.description?.length
                });
                
                if (data.description.length < 200) {
                    sendResponse({
                        success: false,
                        error: `Descrição muito curta (${data.description.length} chars). Role a página até "Sobre a vaga".`,
                        data
                    });
                } else {
                    sendResponse({ success: true, data });
                }
            })
            .catch(error => {
                console.error("❌ Erro:", error);
                sendResponse({ success: false, error: error.message });
            });
        
        return true;
    }
});

console.log("✅ AI Job Assistant - Pronto! (Individual + Collections + Search)");