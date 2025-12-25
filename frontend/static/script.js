// frontend/static/script.js

document.addEventListener('DOMContentLoaded', () => {
    // --- 1. INITIALIZATION ---
    const flaskData = document.getElementById('flask-data').dataset;
    const HERO_DATA = JSON.parse(flaskData.heroData);
    const ALIAS_MAP = JSON.parse(flaskData.aliasMap);
    const ALL_CHAMPION_KEYS = Object.keys(HERO_DATA);

    const heroPool = document.getElementById('hero-pool');
    const searchInput = document.getElementById('hero-search');
    
    // The correct, 20-step BP Order
    const BP_ORDER = ["BB1", "RB1", "BB2", "RB2", "BB3", "RB3", "BP1", "RP1", "RP2", "BP2", "BP3", "RP3", "RB4", "BB4", "RB5", "BB5", "RP4", "BP4", "BP5", "RP5"];
    let currentStep = 0;
    let draftState = { blue_picks: [], red_picks: [], blue_bans: [], red_bans: [] };

    // --- 2. UI SETUP ---
    function initializeApp() {
        populateHeroPool();
        initializePanels();
        updateTurnIndicator();
        getAIRecommendations(); // Get initial recommendations
    }

    function populateHeroPool() {
        ALL_CHAMPION_KEYS.forEach(key => {
            const champ = HERO_DATA[key];
            const img = document.createElement('img');
            img.src = champ.icon;
            img.title = `${champ.name} ${champ.title}`;
            img.className = 'champion-icon';
            img.dataset.championKey = key;
            img.addEventListener('click', () => handleChampionSelect(key));
            heroPool.appendChild(img);
        });
    }

    function initializePanels() {
        const bpDisplays = {
            'blue-bans-display': { size: 'small', count: 5, text: 'B' },
            'red-bans-display': { size: 'small', count: 5, text: 'B' },
            'blue-picks-display': { size: 'large', count: 5, text: 'P' },
            'red-picks-display': { size: 'large', count: 5, text: 'P' }
        };
        for (const [id, config] of Object.entries(bpDisplays)) {
            const panel = document.getElementById(id);
            panel.innerHTML = ''; // Clear previous
            for (let i = 0; i < config.count; i++) {
                const placeholder = document.createElement('div');
                placeholder.className = `champion-placeholder`;
                if (config.size === 'large') {
                    placeholder.style.width = '104px';
                    placeholder.style.height = '104px';
                } else {
                    placeholder.style.width = '52px';
                    placeholder.style.height = '52px';
                }
                placeholder.textContent = config.text;
                panel.appendChild(placeholder);
            }
        }
    }

    function updateTurnIndicator() {
        const turnIndicator = document.querySelector('.turn-indicator span');
        if (currentStep < BP_ORDER.length) {
            const turn = BP_ORDER[currentStep];
            let team = turn.startsWith('B') ? '蓝方' : '红方';
            let action = turn.includes('B') ? 'Ban' : 'Pick';
            turnIndicator.textContent = `${team} ${action}`;
            turnIndicator.style.color = team === '蓝方' ? '#59a6ff' : '#ff5959';
        } else {
            turnIndicator.textContent = '选人结束';
            turnIndicator.style.color = '#cdd';
        }
    }

    // --- 3. CORE LOGIC ---
    async function handleChampionSelect(championKey) {
        if (currentStep >= BP_ORDER.length || document.querySelector(`.hero-pool .champion-icon[data-champion-key="${championKey}"]`).classList.contains('unavailable')) return;
        
        const turn = BP_ORDER[currentStep];
        const team = turn.startsWith('B') ? 'blue' : 'red';
        const isBan = turn.includes('B');
        const stateKey = `${team}_${isBan ? 'bans' : 'picks'}`;
        
        draftState[stateKey].push(championKey);

        updateDraftDisplay(championKey, team, isBan);
        document.querySelector(`.hero-pool .champion-icon[data-champion-key="${championKey}"]`).classList.add('unavailable');
        
        currentStep++;
        updateTurnIndicator();

        // Automatic AI Calls
        await getAIRecommendations();
        if (draftState.blue_picks.length === 5 && draft_state.red_picks.length === 5) {
            await getWinPrediction();
        }
    }

    function updateDraftDisplay(championKey, team, isBan) {
        const panelId = isBan ? `${team}-bans-display` : `${team}-picks-display`;
        const panel = document.getElementById(panelId);
        const placeholder = panel.querySelector('.champion-placeholder');
        if (placeholder) {
            const champData = HERO_DATA[championKey];
            const img = document.createElement('img');
            img.src = champData.icon;
            img.title = champData.name;
            img.className = 'champion-icon';
            if (isBan) img.classList.add('banned');
            placeholder.replaceWith(img);
        }
    }

    // --- 4. AI API CALLS ---
    async function getAIRecommendations() {
        const list = document.getElementById('recommendation-list');
        list.innerHTML = '<div class="recommend-item">AI正在计算...</div>';
        try {
            const response = await fetch('/get_recommendation', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(draftState) });
            const data = await response.json();
            list.innerHTML = '';
            data.forEach(item => {
                const champData = HERO_DATA[item.champion];
                if (!champData) return;
                list.innerHTML += `<div class="recommend-item"><img src="${champData.icon}" alt="${champData.name}"><span class="name">${champData.name}</span><span class="score">${item.score}</span></div>`;
            });
        } catch (error) {
            console.error("Recommendation Error:", error);
            list.innerHTML = '<div class="recommend-item">推荐服务出错</div>';
        }
    }

    async function getWinPrediction() {
        const display = document.getElementById('win-prediction-display');
        display.textContent = 'AI正在计算...';
        try {
            const response = await fetch('/predict_winner', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(draftState) });
            const data = await response.json();
            const blueProb = data.blue_win_probability;
            const redProb = 100 - blueProb;
            display.innerHTML = `<span style="color: #59a6ff;">${blueProb.toFixed(1)}%</span> / <span style="color: #ff5959;">${redProb.toFixed(1)}%</span>`;
        } catch (error) {
            console.error("Win Prediction Error:", error);
            display.textContent = '预测出错';
        }
    }

    // --- 5. SEARCH FILTER ---
    searchInput.addEventListener('input', (e) => {
        const searchTerm = e.target.value.toLowerCase();
        document.querySelectorAll('.hero-pool .champion-icon').forEach(icon => {
            const championKey = icon.dataset.championKey;
            const champData = HERO_DATA[championKey];
            const aliasMatch = Object.entries(ALIAS_MAP).find(([alias, key]) => key === championKey && alias.includes(searchTerm));
            
            if (!searchTerm || aliasMatch || championKey.toLowerCase().includes(searchTerm) || champData.name.toLowerCase().includes(searchTerm)) {
                icon.style.display = 'block';
            } else {
                icon.style.display = 'none';
            }
        });
    });

    // --- GO ---
    initializeApp();
});
