/**
 * ContadorMX - Aplicacion principal.
 */
document.addEventListener('DOMContentLoaded', () => {
    // ============== Navigation ==============
    const navBtns = document.querySelectorAll('.nav-btn');
    const sections = document.querySelectorAll('.section');
    const cardActions = document.querySelectorAll('.card-action');

    function showSection(name) {
        sections.forEach(s => s.classList.remove('active'));
        navBtns.forEach(b => b.classList.remove('active'));
        const section = document.getElementById(`section-${name}`);
        const btn = document.querySelector(`.nav-btn[data-section="${name}"]`);
        if (section) section.classList.add('active');
        if (btn) btn.classList.add('active');

        if (name === 'calendario' && !calendarLoaded) {
            loadCalendar();
            loadUpcoming();
        }
    }

    navBtns.forEach(btn => {
        btn.addEventListener('click', () => showSection(btn.dataset.section));
    });

    cardActions.forEach(card => {
        card.addEventListener('click', () => showSection(card.dataset.section));
    });

    // ============== Auth ==============
    const authModal = document.getElementById('auth-modal');
    const loginContainer = document.getElementById('login-form-container');
    const registerContainer = document.getElementById('register-form-container');

    document.getElementById('btn-login').addEventListener('click', () => {
        loginContainer.classList.remove('hidden');
        registerContainer.classList.add('hidden');
        authModal.classList.remove('hidden');
    });

    document.getElementById('btn-register').addEventListener('click', () => {
        loginContainer.classList.add('hidden');
        registerContainer.classList.remove('hidden');
        authModal.classList.remove('hidden');
    });

    document.getElementById('modal-close').addEventListener('click', () => {
        authModal.classList.add('hidden');
    });

    document.querySelector('.modal-overlay').addEventListener('click', () => {
        authModal.classList.add('hidden');
    });

    document.getElementById('switch-to-register').addEventListener('click', (e) => {
        e.preventDefault();
        loginContainer.classList.add('hidden');
        registerContainer.classList.remove('hidden');
    });

    document.getElementById('switch-to-login').addEventListener('click', (e) => {
        e.preventDefault();
        loginContainer.classList.remove('hidden');
        registerContainer.classList.add('hidden');
    });

    function updateAuthUI(user) {
        if (user) {
            document.getElementById('auth-section').classList.add('hidden');
            document.getElementById('user-section').classList.remove('hidden');
            document.getElementById('user-name').textContent = user.nombre;
        } else {
            document.getElementById('auth-section').classList.remove('hidden');
            document.getElementById('user-section').classList.add('hidden');
        }
    }

    document.getElementById('form-login').addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = e.target.querySelector('button[type="submit"]');
        setLoading(btn, true);
        try {
            const data = await API.post('/auth/login', {
                email: document.getElementById('login-email').value,
                password: document.getElementById('login-password').value,
            });
            API.setTokens(data.access_token, data.refresh_token);
            const user = await API.get('/auth/me');
            updateAuthUI(user);
            authModal.classList.add('hidden');
            notify('Sesion iniciada', 'success');
        } catch (err) {
            notify(err.message, 'error');
        } finally {
            setLoading(btn, false);
        }
    });

    document.getElementById('form-register').addEventListener('submit', async (e) => {
        e.preventDefault();
        const btn = e.target.querySelector('button[type="submit"]');
        setLoading(btn, true);
        try {
            const data = await API.post('/auth/register', {
                nombre: document.getElementById('reg-nombre').value,
                email: document.getElementById('reg-email').value,
                password: document.getElementById('reg-password').value,
                tipo_persona: document.getElementById('reg-tipo').value,
                regimen_fiscal: document.getElementById('reg-regimen').value || null,
            });
            API.setTokens(data.access_token, data.refresh_token);
            const user = await API.get('/auth/me');
            updateAuthUI(user);
            authModal.classList.add('hidden');
            notify('Cuenta creada', 'success');
        } catch (err) {
            notify(err.message, 'error');
        } finally {
            setLoading(btn, false);
        }
    });

    document.getElementById('btn-logout').addEventListener('click', () => {
        API.clearTokens();
        updateAuthUI(null);
        notify('Sesion cerrada');
    });

    // Verificar sesion al cargar
    if (API.token) {
        API.get('/auth/me').then(updateAuthUI).catch(() => {
            API.clearTokens();
            updateAuthUI(null);
        });
    }

    // ============== Chat ==============
    const chatInput = document.getElementById('chat-input');
    const chatMessages = document.getElementById('chat-messages');
    const suggestionBtns = document.querySelectorAll('.suggestion-btn');

    async function sendMessage(text) {
        if (!text.trim()) return;

        // Limpiar welcome
        const welcome = chatMessages.querySelector('.chat-welcome');
        if (welcome) welcome.remove();

        // Mensaje del usuario
        appendMessage('user', text);
        chatInput.value = '';

        // Indicador de carga
        const loadingId = showTypingIndicator();

        // Llamar API
        try {
            const data = await API.post('/chat', { message: text });
            removeTypingIndicator(loadingId);
            appendMessage('assistant', data.response, data.sources, data.llm_provider);
        } catch (err) {
            removeTypingIndicator(loadingId);
            appendMessage('assistant', `Error: ${err.message}`);
        }
    }

    function appendMessage(role, content, sources = [], provider = '') {
        const msg = document.createElement('div');
        msg.className = `message ${role}`;

        const bubbleContent = role === 'assistant'
            ? renderMarkdown(content)
            : escapeHtml(content);
        let html = `<div class="message-bubble">${bubbleContent}</div>`;
        if (sources && sources.length > 0) {
            html += `<div class="message-sources">Fuentes: ${sources.join(', ')}</div>`;
        }
        if (provider) {
            html += `<div class="message-meta">via ${provider}</div>`;
        }

        msg.innerHTML = html;
        chatMessages.appendChild(msg);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    function renderMarkdown(text) {
        if (typeof marked === 'undefined') return escapeHtml(text);
        try {
            return marked.parse(text, { breaks: true, gfm: true });
        } catch (e) {
            return escapeHtml(text);
        }
    }

    function showTypingIndicator() {
        const id = 'typing-' + Date.now();
        const el = document.createElement('div');
        el.className = 'message assistant';
        el.id = id;
        el.innerHTML = '<div class="message-bubble typing-indicator"><span></span><span></span><span></span></div>';
        chatMessages.appendChild(el);
        chatMessages.scrollTop = chatMessages.scrollHeight;
        return id;
    }

    function removeTypingIndicator(id) {
        const el = document.getElementById(id);
        if (el) el.remove();
    }

    document.getElementById('btn-send').addEventListener('click', () => {
        sendMessage(chatInput.value);
    });

    chatInput.addEventListener('keydown', (e) => {
        if (e.key === 'Enter') sendMessage(chatInput.value);
    });

    suggestionBtns.forEach(btn => {
        btn.addEventListener('click', () => sendMessage(btn.textContent));
    });

    // Nueva conversacion
    document.getElementById('btn-new-chat').addEventListener('click', () => {
        chatMessages.innerHTML = `
            <div class="chat-welcome">
                <h3>Chat Fiscal Inteligente</h3>
                <p>Preguntame sobre la ley fiscal mexicana 2026. Mis respuestas estan basadas en la legislacion vigente.</p>
                <div class="chat-suggestions">
                    <button class="suggestion-btn">Que es RESICO y que ventajas tiene?</button>
                    <button class="suggestion-btn">Cuales son mis obligaciones fiscales como freelancer?</button>
                    <button class="suggestion-btn">Que tipo de sociedad me conviene para una startup?</button>
                    <button class="suggestion-btn">Que cambio con la reforma fiscal 2026?</button>
                </div>
            </div>`;
        chatMessages.querySelectorAll('.suggestion-btn').forEach(btn => {
            btn.addEventListener('click', () => sendMessage(btn.textContent));
        });
    });

    // ============== Calculadoras ==============
    const calcTabs = document.querySelectorAll('.calc-tab');
    const calcPanels = document.querySelectorAll('.calc-panel');

    calcTabs.forEach(tab => {
        tab.addEventListener('click', () => {
            calcTabs.forEach(t => t.classList.remove('active'));
            calcPanels.forEach(p => p.classList.remove('active'));
            tab.classList.add('active');
            document.getElementById(`calc-${tab.dataset.calc}`).classList.add('active');
        });
    });

    // ISR Calculator
    document.getElementById('form-isr').addEventListener('submit', async (e) => {
        e.preventDefault();
        const resultDiv = document.getElementById('result-isr');
        const btn = e.target.querySelector('button[type="submit"]');
        setLoading(btn, true, 'Calculando...');
        try {
            const data = await API.post('/calc/isr/persona-fisica', {
                ingreso_mensual: parseFloat(document.getElementById('isr-ingreso').value),
                regimen: document.getElementById('isr-regimen').value,
                periodo: 'mensual',
                deducciones_autorizadas: parseFloat(document.getElementById('isr-deducciones').value) || 0,
            });
            const r = data.resultado;
            resultDiv.innerHTML = `
                <h4>Resultado del Calculo ISR</h4>
                <div class="result-row"><span>Regimen:</span><span>${r.regimen_usado}</span></div>
                <div class="result-row"><span>Ingreso gravable:</span><span>${Fmt.money(r.ingreso_gravable)}</span></div>
                <div class="result-row"><span>Limite inferior:</span><span>${Fmt.money(r.limite_inferior)}</span></div>
                <div class="result-row"><span>Excedente:</span><span>${Fmt.money(r.excedente)}</span></div>
                <div class="result-row"><span>% sobre excedente:</span><span>${Fmt.percent(r.porcentaje_excedente)}</span></div>
                <div class="result-row"><span>Impuesto marginal:</span><span>${Fmt.money(r.impuesto_marginal)}</span></div>
                <div class="result-row"><span>Cuota fija:</span><span>${Fmt.money(r.cuota_fija)}</span></div>
                <div class="result-row"><span>ISR causado:</span><span>${Fmt.money(r.isr_causado)}</span></div>
                ${r.subsidio_empleo > 0 ? `<div class="result-row"><span>Subsidio al empleo:</span><span>-${Fmt.money(r.subsidio_empleo)}</span></div>` : ''}
                <div class="result-row result-total"><span>ISR a pagar:</span><span>${Fmt.money(r.isr_a_pagar)}</span></div>
                <div class="result-row"><span>Tasa efectiva:</span><span>${Fmt.percent(r.tasa_efectiva)}</span></div>
                <div class="result-disclaimer">${data.disclaimer}</div>
            `;
            resultDiv.classList.remove('hidden');
        } catch (err) {
            resultDiv.innerHTML = `<p class="calc-error">Error: ${err.message}</p>`;
            resultDiv.classList.remove('hidden');
        } finally {
            setLoading(btn, false, 'Calcular ISR');
        }
    });

    // IVA Calculator
    document.getElementById('form-iva').addEventListener('submit', async (e) => {
        e.preventDefault();
        const resultDiv = document.getElementById('result-iva');
        const btn = e.target.querySelector('button[type="submit"]');
        setLoading(btn, true, 'Calculando...');
        try {
            const data = await API.post('/calc/iva', {
                monto_operacion: parseFloat(document.getElementById('iva-monto').value),
                tipo_operacion: document.getElementById('iva-tipo').value,
                iva_acreditable: parseFloat(document.getElementById('iva-acreditable').value) || 0,
            });
            resultDiv.innerHTML = `
                <h4>Resultado del Calculo IVA</h4>
                <div class="result-row"><span>Monto de operacion:</span><span>${Fmt.money(data.monto_operacion)}</span></div>
                <div class="result-row"><span>Tasa aplicada:</span><span>${Fmt.percent(data.tasa_aplicada)}</span></div>
                <div class="result-row"><span>IVA trasladado:</span><span>${Fmt.money(data.iva_trasladado)}</span></div>
                <div class="result-row"><span>IVA acreditable:</span><span>${Fmt.money(data.iva_acreditable)}</span></div>
                <div class="result-row result-total"><span>IVA a pagar:</span><span>${Fmt.money(data.iva_a_pagar)}</span></div>
                <div class="result-row"><span>Total con IVA:</span><span>${Fmt.money(data.monto_total_con_iva)}</span></div>
            `;
            resultDiv.classList.remove('hidden');
        } catch (err) {
            resultDiv.innerHTML = `<p class="calc-error">Error: ${err.message}</p>`;
            resultDiv.classList.remove('hidden');
        } finally {
            setLoading(btn, false, 'Calcular IVA');
        }
    });

    // IMSS Calculator
    document.getElementById('form-imss').addEventListener('submit', async (e) => {
        e.preventDefault();
        const resultDiv = document.getElementById('result-imss');
        const btn = e.target.querySelector('button[type="submit"]');
        setLoading(btn, true, 'Calculando...');
        try {
            const data = await API.post('/calc/imss', {
                salario_base_cotizacion: parseFloat(document.getElementById('imss-salario').value),
                num_trabajadores: parseInt(document.getElementById('imss-trabajadores').value),
                riesgo_trabajo: document.getElementById('imss-riesgo').value,
            });
            let ramosHtml = '';
            if (data.desglose_ramos) {
                for (const [ramo, info] of Object.entries(data.desglose_ramos)) {
                    const label = ramo.replace(/_/g, ' ').replace(/\b\w/g, c => c.toUpperCase());
                    const monto = typeof info === 'object' ? info.total || info.patron || 0 : info;
                    ramosHtml += `<div class="result-row"><span>${label}:</span><span>${Fmt.money(monto)}</span></div>`;
                }
            }
            resultDiv.innerHTML = `
                <h4>Cuotas IMSS Patronales 2026</h4>
                ${ramosHtml}
                <hr style="border:none;border-top:1px solid var(--color-border);margin:8px 0">
                <div class="result-row"><span>Cuota patronal mensual:</span><span>${Fmt.money(data.cuota_patronal_mensual)}</span></div>
                <div class="result-row"><span>Cuota obrera mensual:</span><span>${Fmt.money(data.cuota_obrera_mensual)}</span></div>
                <div class="result-row result-total"><span>Total mensual:</span><span>${Fmt.money(data.total_mensual)}</span></div>
                <div class="result-row"><span>Factor de integracion:</span><span>${data.factor_integracion.toFixed(4)}</span></div>
                ${data.notas && data.notas.length > 0 ? '<div class="result-disclaimer">' + data.notas.join('<br>') + '</div>' : ''}
            `;
            resultDiv.classList.remove('hidden');
        } catch (err) {
            resultDiv.innerHTML = `<p class="calc-error">Error: ${err.message}</p>`;
            resultDiv.classList.remove('hidden');
        } finally {
            setLoading(btn, false, 'Calcular Cuotas IMSS');
        }
    });

    // Comparador
    document.getElementById('form-comparador').addEventListener('submit', async (e) => {
        e.preventDefault();
        const resultDiv = document.getElementById('result-comparador');
        const btn = e.target.querySelector('button[type="submit"]');
        setLoading(btn, true, 'Comparando...');
        try {
            const data = await API.post('/calc/compare-regimes', {
                ingreso_anual_estimado: parseFloat(document.getElementById('comp-ingreso').value),
                tipo_persona: document.getElementById('comp-tipo').value,
                gastos_deducibles_estimados: parseFloat(document.getElementById('comp-gastos').value) || 0,
            });
            let html = '<h4>Comparacion de Regimenes Fiscales</h4>';
            html += '<div class="table-wrap"><table class="compare-table">';
            html += '<thead><tr><th>Regimen</th><th>ISR Anual</th><th>Carga Total</th><th>Tasa Efectiva</th><th>Elegible</th></tr></thead><tbody>';
            for (const c of data.comparaciones) {
                const isRec = c.regimen === data.recomendacion;
                html += `<tr class="${isRec ? 'row-recommended' : ''}">
                    <td>${c.regimen}${isRec ? ' <span class="badge-rec">Recomendado</span>' : ''}</td>
                    <td>${Fmt.money(c.isr_estimado_anual)}</td>
                    <td>${Fmt.money(c.carga_fiscal_total)}</td>
                    <td>${Fmt.percent(c.tasa_efectiva)}</td>
                    <td>${c.elegible ? '<span style="color:var(--color-success)">Si</span>' : '<span style="color:var(--color-danger)">No</span>'}</td>
                </tr>`;
                if (isRec && c.ventajas && c.ventajas.length > 0) {
                    html += `<tr class="row-recommended"><td colspan="5" style="font-size:0.8rem;color:var(--color-text-secondary)">
                        <strong>Ventajas:</strong> ${c.ventajas.join(' | ')}
                    </td></tr>`;
                }
            }
            html += '</tbody></table></div>';
            if (data.ahorro_estimado > 0) {
                html += `<div class="result-total" style="margin-top:12px">Ahorro estimado anual: ${Fmt.money(data.ahorro_estimado)}</div>`;
            }
            html += `<p style="font-size:0.85rem;margin-top:8px;color:var(--color-text-secondary)">${data.razon_recomendacion}</p>`;
            html += `<div class="result-disclaimer">${data.disclaimer}</div>`;
            resultDiv.innerHTML = html;
            resultDiv.classList.remove('hidden');
        } catch (err) {
            resultDiv.innerHTML = `<p class="calc-error">Error: ${err.message}</p>`;
            resultDiv.classList.remove('hidden');
        } finally {
            setLoading(btn, false, 'Comparar Regimenes');
        }
    });

    // ============== Wizard ==============
    let wizardSessionId = null;

    document.getElementById('btn-start-wizard').addEventListener('click', async () => {
        const btn = document.getElementById('btn-start-wizard');
        setLoading(btn, true, 'Iniciando...');
        try {
            const data = await API.post('/wizard/start', { tipo_persona: 'fisica' });
            wizardSessionId = data.session_id;
            document.getElementById('wizard-result').classList.add('hidden');
            renderWizardStep(data);
        } catch (err) {
            notify(err.message, 'error');
        } finally {
            setLoading(btn, false, 'Comenzar Guia');
        }
    });

    function renderWizardStep(data) {
        const content = document.getElementById('wizard-content');
        const progress = document.getElementById('progress-fill');
        const progressText = document.getElementById('progress-text');

        // Wizard completado: mostrar resultado
        if (data.completed) {
            progress.style.width = '100%';
            progressText.textContent = 'Completado';
            content.innerHTML = '<p style="text-align:center;color:var(--color-text-secondary)">Generando recomendacion...</p>';
            loadWizardResult(data.session_id || wizardSessionId);
            return;
        }

        if (data.current_step) {
            const step = data.current_step;
            progress.style.width = `${data.progress_percent}%`;
            progressText.textContent = `Paso ${step.step_number} de ${step.total_steps || 8}`;

            let optionsHtml = '<div class="wizard-options">';
            if (step.options) {
                for (const opt of step.options) {
                    optionsHtml += `<button class="wizard-option" data-value="${opt.value}">
                        <strong>${opt.label}</strong>
                        ${opt.description ? `<span class="wizard-option-desc">${opt.description}</span>` : ''}
                    </button>`;
                }
            }
            optionsHtml += '</div>';

            content.innerHTML = `
                <div class="wizard-question">
                    <h3>${step.question}</h3>
                    <p>${step.description || ''}</p>
                    ${optionsHtml}
                </div>
            `;

            content.querySelectorAll('.wizard-option').forEach(opt => {
                opt.addEventListener('click', async () => {
                    content.querySelectorAll('.wizard-option').forEach(o => o.classList.remove('selected'));
                    opt.classList.add('selected');
                    opt.style.pointerEvents = 'none';
                    try {
                        const next = await API.post('/wizard/step', {
                            session_id: data.session_id || wizardSessionId,
                            step_number: step.step_number,
                            answer: { value: opt.dataset.value },
                        });
                        renderWizardStep(next);
                    } catch (err) {
                        notify(err.message, 'error');
                        opt.style.pointerEvents = '';
                    }
                });
            });
        }
    }

    async function loadWizardResult(sessionId) {
        const content = document.getElementById('wizard-content');
        const resultDiv = document.getElementById('wizard-result');
        try {
            const rec = await API.get(`/wizard/result/${sessionId}`);
            content.innerHTML = '';

            // Sociedades recomendadas
            let html = '<h3>Resultado de tu Evaluacion</h3>';

            html += '<div class="wizard-section"><h4>Sociedades Recomendadas</h4><div class="wizard-cards">';
            for (const s of rec.sociedades_recomendadas) {
                html += `<div class="wizard-rec-card">
                    <div class="rec-card-header">${s.tipo_sociedad}</div>
                    <div class="rec-card-score">Puntaje: ${Math.round(s.score_match)}/100</div>
                    <p>${s.nombre_completo || ''}</p>
                    ${s.capital_minimo != null ? `<p class="rec-card-detail">Capital minimo: ${Fmt.money(s.capital_minimo)}</p>` : ''}
                    ${s.ventajas ? '<div class="rec-card-pros"><strong>Ventajas:</strong><ul>' + s.ventajas.map(v => `<li>${v}</li>`).join('') + '</ul></div>' : ''}
                    ${s.desventajas ? '<div class="rec-card-cons"><strong>Desventajas:</strong><ul>' + s.desventajas.map(v => `<li>${v}</li>`).join('') + '</ul></div>' : ''}
                </div>`;
            }
            html += '</div></div>';

            // Regimenes recomendados
            html += '<div class="wizard-section"><h4>Regimenes Fiscales Recomendados</h4><div class="wizard-cards">';
            for (const r of rec.regimenes_recomendados) {
                html += `<div class="wizard-rec-card">
                    <div class="rec-card-header">${r.regimen} (${r.clave_sat})</div>
                    <div class="rec-card-score">Puntaje: ${Math.round(r.score_match)}/100</div>
                    ${r.isr_estimado_mensual != null ? `<p class="rec-card-detail">ISR estimado mensual: ${Fmt.money(r.isr_estimado_mensual)}</p>` : ''}
                    ${r.obligaciones && r.obligaciones.length > 0 ? '<div class="rec-card-obligations"><strong>Obligaciones:</strong><ul>' + r.obligaciones.map(o => `<li>${o}</li>`).join('') + '</ul></div>' : ''}
                </div>`;
            }
            html += '</div></div>';

            // Carga fiscal estimada
            html += `<div class="wizard-section">
                <h4>Carga Fiscal Estimada Mensual</h4>
                <div class="wizard-fiscal-total">${Fmt.money(rec.carga_fiscal_estimada_mensual)}</div>
            </div>`;

            // Checklist de tramites
            html += '<div class="wizard-section"><h4>Checklist de Tramites</h4><div class="wizard-checklist">';
            for (const t of rec.checklist_tramites) {
                html += `<div class="checklist-item">
                    <span class="checklist-icon">&#9744;</span>
                    <div>
                        <strong>${t.tramite}</strong>
                        ${t.donde ? `<span class="checklist-where">${t.donde}</span>` : ''}
                        ${t.descripcion ? `<p class="checklist-desc">${t.descripcion}</p>` : ''}
                        ${t.documentos_necesarios ? `<p class="checklist-docs">Docs: ${t.documentos_necesarios.join(', ')}</p>` : ''}
                    </div>
                </div>`;
            }
            html += '</div></div>';

            // Notas importantes
            if (rec.notas_importantes && rec.notas_importantes.length > 0) {
                html += '<div class="wizard-section wizard-notes"><h4>Notas Importantes</h4><ul>';
                for (const n of rec.notas_importantes) {
                    html += `<li>${n}</li>`;
                }
                html += '</ul></div>';
            }

            // Boton reiniciar
            html += '<div style="text-align:center;margin-top:24px"><button class="btn btn-primary btn-lg" id="btn-restart-wizard">Hacer otra evaluacion</button></div>';

            resultDiv.innerHTML = html;
            resultDiv.classList.remove('hidden');

            document.getElementById('btn-restart-wizard').addEventListener('click', () => {
                resultDiv.classList.add('hidden');
                resultDiv.innerHTML = '';
                const content = document.getElementById('wizard-content');
                content.innerHTML = '<button class="btn btn-primary btn-lg" id="btn-start-wizard">Comenzar Guia</button>';
                document.getElementById('btn-start-wizard').addEventListener('click', startWizard);
                document.getElementById('progress-fill').style.width = '0%';
                document.getElementById('progress-text').textContent = 'Paso 0 de 0';
            });

        } catch (err) {
            content.innerHTML = `<p class="calc-error">Error al cargar resultado: ${err.message}</p>`;
        }
    }

    async function startWizard() {
        const btn = document.getElementById('btn-start-wizard');
        setLoading(btn, true, 'Iniciando...');
        try {
            const data = await API.post('/wizard/start', { tipo_persona: 'fisica' });
            wizardSessionId = data.session_id;
            document.getElementById('wizard-result').classList.add('hidden');
            renderWizardStep(data);
        } catch (err) {
            notify(err.message, 'error');
        } finally {
            setLoading(btn, false, 'Comenzar Guia');
        }
    }

    // ============== Calendario Fiscal ==============
    let calendarLoaded = false;

    const calRegimenSelect = document.getElementById('cal-regimen');
    const calTipoSelect = document.getElementById('cal-tipo-persona');

    calRegimenSelect.addEventListener('change', () => loadCalendar());
    calTipoSelect.addEventListener('change', () => loadCalendar());

    async function loadCalendar() {
        const grid = document.getElementById('calendar-grid');
        const params = new URLSearchParams({ year: 2026 });

        const regimen = calRegimenSelect.value;
        const tipo = calTipoSelect.value;
        if (regimen !== 'todos') params.set('regimen', regimen);
        if (tipo !== 'ambos') params.set('tipo_persona', tipo);

        grid.innerHTML = '<p style="text-align:center;color:var(--color-text-secondary)">Cargando eventos...</p>';

        try {
            const data = await API.get(`/calendar/events?${params}`);
            calendarLoaded = true;

            if (!data.eventos || data.eventos.length === 0) {
                grid.innerHTML = '<p style="text-align:center;color:var(--color-text-secondary)">No hay eventos para los filtros seleccionados.</p>';
                return;
            }

            // Agrupar por mes
            const months = {};
            for (const ev of data.eventos) {
                const m = parseInt(ev.fecha_limite.split('-')[1]);
                if (!months[m]) months[m] = [];
                months[m].push(ev);
            }

            const monthNames = ['', 'Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio',
                'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre'];

            let html = '<div class="calendar-months">';
            for (let m = 1; m <= 12; m++) {
                const events = months[m] || [];
                const isCurrentMonth = new Date().getMonth() + 1 === m;
                html += `<div class="calendar-month${isCurrentMonth ? ' current-month' : ''}">
                    <div class="month-header">${monthNames[m]}</div>
                    <div class="month-count">${events.length} evento${events.length !== 1 ? 's' : ''}</div>
                    <div class="month-events">`;
                for (const ev of events.slice(0, 4)) {
                    const day = ev.fecha_limite.split('-')[2];
                    const typeClass = ev.tipo === 'declaracion_mensual' ? 'type-decl' :
                                      ev.tipo === 'pago_imss' ? 'type-imss' :
                                      ev.tipo === 'declaracion_anual' ? 'type-anual' : 'type-other';
                    html += `<div class="month-event ${typeClass}">
                        <span class="event-day">${day}</span> ${ev.titulo.substring(0, 30)}
                    </div>`;
                }
                if (events.length > 4) {
                    html += `<div class="month-event-more">+${events.length - 4} mas</div>`;
                }
                html += '</div></div>';
            }
            html += '</div>';

            // Leyenda
            html += `<div class="calendar-legend">
                <span class="legend-item"><span class="legend-dot type-decl"></span>Declaraciones</span>
                <span class="legend-item"><span class="legend-dot type-imss"></span>IMSS</span>
                <span class="legend-item"><span class="legend-dot type-anual"></span>Anuales</span>
                <span class="legend-item"><span class="legend-dot type-other"></span>Otros</span>
                <span style="margin-left:auto;font-size:0.8rem;color:var(--color-text-secondary)">Total: ${data.total_eventos} eventos</span>
            </div>`;

            grid.innerHTML = html;

        } catch (err) {
            grid.innerHTML = `<p class="calc-error">Error al cargar calendario: ${err.message}</p>`;
        }
    }

    async function loadUpcoming() {
        const list = document.getElementById('events-list');
        try {
            const data = await API.get('/calendar/upcoming?days=60');
            if (!data.eventos || data.eventos.length === 0) {
                list.innerHTML = '<p style="color:var(--color-text-secondary)">No hay eventos proximos.</p>';
                return;
            }

            let html = '';
            for (const ev of data.eventos) {
                const fecha = new Date(ev.fecha_limite + 'T00:00:00');
                const hoy = new Date();
                hoy.setHours(0,0,0,0);
                const diffDays = Math.ceil((fecha - hoy) / (1000 * 60 * 60 * 24));
                const urgency = diffDays <= 5 ? 'urgent' : diffDays <= 15 ? 'soon' : '';

                html += `<div class="event-item ${urgency}">
                    <div class="event-date">
                        <div>${fecha.toLocaleDateString('es-MX', { day: '2-digit' })}</div>
                        <div>${fecha.toLocaleDateString('es-MX', { month: 'short' })}</div>
                    </div>
                    <div class="event-info">
                        <h4>${ev.titulo}</h4>
                        <p>${ev.descripcion || ''}</p>
                        ${diffDays <= 0 ? '<span class="event-badge obligatorio">Hoy</span>' :
                          diffDays <= 5 ? `<span class="event-badge obligatorio">En ${diffDays} dias</span>` :
                          `<span class="event-badge informativa">En ${diffDays} dias</span>`}
                    </div>
                </div>`;
            }
            list.innerHTML = html;

        } catch (err) {
            list.innerHTML = `<p class="calc-error">Error: ${err.message}</p>`;
        }
    }

    // ============== Helpers ==============
    function notify(text, type = '') {
        const el = document.getElementById('notification');
        const textEl = document.getElementById('notification-text');
        textEl.textContent = text;
        el.className = `notification ${type}`;
        el.classList.remove('hidden');
        setTimeout(() => el.classList.add('hidden'), 3000);
    }

    function escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    function setLoading(btn, loading, text = '') {
        if (!btn) return;
        if (loading) {
            btn._originalText = btn.textContent;
            btn.textContent = text || 'Cargando...';
            btn.disabled = true;
        } else {
            btn.textContent = text || btn._originalText || 'Enviar';
            btn.disabled = false;
        }
    }
});
