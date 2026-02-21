// 故障原因查询系统前端脚本

document.addEventListener('DOMContentLoaded', function() {
    // 获取DOM元素
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const faultResults = document.getElementById('faultResults');
    const stats = document.getElementById('stats');
    const faultCount = document.getElementById('faultCount');
    const templateCount = document.getElementById('templateCount');
    const keywordDisplay = document.getElementById('keywordDisplay');
    
    // 示例关键词按钮
    const exampleBtns = document.querySelectorAll('.example-btn');
    
    // API基础URL
    const API_BASE_URL = 'http://localhost:8002';
    
    // 搜索函数
    async function search(keyword) {
        console.log('搜索函数被调用，关键词:', keyword);
        if (!keyword || keyword.trim() === '') {
            alert('请输入搜索关键词');
            return;
        }
        
        // 显示加载状态
        showLoading();
        
        try {
            const url = `${API_BASE_URL}/search?keyword=${encodeURIComponent(keyword)}`;
            console.log('请求URL:', url);
            const response = await fetch(url);
            
            if (!response.ok) {
                throw new Error(`HTTP错误: ${response.status}`);
            }
            
            const data = await response.json();
            console.log('API响应数据:', data);
            
            // 更新统计信息
            updateStats(data);
            
            // 显示结果
            displayResults(data);
            
        } catch (error) {
            console.error('搜索出错:', error);
            showError('搜索失败: ' + error.message);
        }
    }
    
    // 显示加载状态
    function showLoading() {
        faultResults.innerHTML = '<div class="loading">正在搜索故障原因...</div>';
        stats.style.display = 'none';
    }
    
    // 显示错误
    function showError(message) {
        faultResults.innerHTML = `<div class="no-results">${message}</div>`;
        stats.style.display = 'none';
    }
    
    // 更新统计信息
    function updateStats(data) {
        faultCount.textContent = data.fault_count || 0;
        templateCount.textContent = data.template_count || 0;
        keywordDisplay.textContent = data.keyword || '';
        stats.style.display = 'flex';
    }
    
    // 显示整合结果（故障原因与匹配的模板）- 使用新的视觉分组
    function displayIntegratedResults(data) {
        console.log('显示整合结果，数据:', data);
        
        // 检查是否为整合版本
        const isIntegrated = data.integrated || false;
        const faults = data.fault_reason || [];
        
        if (!faults || faults.length === 0) {
            faultResults.innerHTML = '<div class="no-results">未找到相关故障原因</div>';
            return;
        }
        
        // 构建故障原因HTML（使用新的视觉分组）
        let faultHtml = '';
        faults.forEach((fault, index) => {
            // 构建专业标签
            const professionTag = fault.专业 ? `<span class="professional-tag">${escapeHtml(fault.专业)}</span>` : '';
            
            // 构建类别标签
            const categoryTag = fault.A ? `<span class="category-tag">${escapeHtml(fault.A)}</span>` : '';
            
            faultHtml += `
                <div class="fault-section">
                    <div class="fault-header">
                        故障原因 ${index + 1}
                        ${professionTag}
                        ${categoryTag}
                    </div>
                    
                    <div class="result-content">
                        <div class="result-field">
                            <span class="field-label">A(类别):</span>
                            <span class="field-value">${escapeHtml(fault.A || '')}</span>
                        </div>
                        <div class="result-field">
                            <span class="field-label">B(细分一):</span>
                            <span class="field-value">${escapeHtml(fault.B || '')}</span>
                        </div>
                        <div class="result-field">
                            <span class="field-label">C(细分二):</span>
                            <span class="field-value red-text-bold">${escapeHtml(fault.C || '')}</span>
                        </div>
                        <div class="result-field">
                            <span class="field-label">D(处理措施):</span>
                            <span class="field-value red-text-bold">${escapeHtml(fault.D || '')}</span>
                        </div>
            `;
            
            // 显示实际故障原因
            for (let i = 1; i <= 6; i++) {
                const faultKey = `实际故障原因${i}`;
                if (fault[faultKey]) {
                    faultHtml += `
                        <div class="result-field">
                            <span class="field-label">${faultKey}:</span>
                            <span class="field-value ${i === 1 ? 'bold-text' : ''}">${escapeHtml(fault[faultKey])}</span>
                        </div>
                    `;
                }
            }
            
            // 显示匹配的模板
            const matchedTemplates = fault.matched_templates || [];
            if (matchedTemplates.length > 0) {
                faultHtml += `
                    <div class="template-group">
                        <div class="template-group-header">
                            匹配的回单模板 (${matchedTemplates.length}个)
                            <span class="template-match-badge">匹配</span>
                        </div>
                `;
                
                matchedTemplates.forEach((template, tIndex) => {
                    const matchKeywords = template.匹配关键词 || [];
                    const keywordTags = matchKeywords.length > 0 
                        ? matchKeywords.map(kw => `<span class="keyword-tag">${escapeHtml(kw)}</span>`).join('')
                        : '';
                    
                    faultHtml += `
                        <div class="template-card">
                            <div class="template-card-header">
                                模板 ${tIndex + 1}: ${escapeHtml(template['故障场景/类型'] || '')}
                                ${template.专业分类 ? `<span class="professional-tag">${escapeHtml(template.专业分类)}</span>` : ''}
                            </div>
                    `;
                    
                    if (template.遗留隐患说明) {
                        faultHtml += `
                            <div class="result-field">
                                <span class="field-label">遗留隐患说明:</span>
                                <span class="field-value">${escapeHtml(template.遗留隐患说明)}</span>
                            </div>
                        `;
                    }
                    
                    if (template.填写模板) {
                        faultHtml += `
                            <div class="result-field">
                                <span class="field-label">填写模板:</span>
                                <span class="field-value red-text-bold" style="white-space: pre-wrap;">${escapeHtml(template.填写模板)}</span>
                            </div>
                        `;
                    }
                    
                    if (template.填写要点) {
                        faultHtml += `
                            <div class="result-field">
                                <span class="field-label">填写要点:</span>
                                <span class="field-value">${escapeHtml(template.填写要点)}</span>
                            </div>
                        `;
                    }
                    
                    if (keywordTags) {
                        faultHtml += `
                            <div class="result-field">
                                <span class="field-label">匹配关键词:</span>
                                <span class="field-value keyword-tags">${keywordTags}</span>
                            </div>
                        `;
                    }
                    
                    faultHtml += `</div>`;
                });
                
                faultHtml += `</div>`;
            } else {
                faultHtml += `
                    <div class="template-group">
                        <div class="template-group-header">匹配的回单模板</div>
                        <div class="no-template">未找到匹配的回单模板</div>
                    </div>
                `;
            }
            
            faultHtml += `
                    </div>
                </div>
            `;
        });
        
        faultResults.innerHTML = faultHtml;
        
        // 添加折叠/展开功能
        addCollapseFunctionality();
    }
    
    // 添加折叠/展开功能
    function addCollapseFunctionality() {
        // 为每个模板组添加折叠按钮
        const templateGroups = document.querySelectorAll('.template-group');
        templateGroups.forEach(group => {
            const templates = group.querySelectorAll('.template-card');
            if (templates.length > 2) {
                // 如果模板数量超过2个，添加折叠功能
                const collapseBtn = document.createElement('button');
                collapseBtn.className = 'collapse-btn';
                collapseBtn.textContent = '展开全部';
                collapseBtn.dataset.collapsed = 'true';
                
                // 默认折叠多余的模板
                for (let i = 2; i < templates.length; i++) {
                    templates[i].style.display = 'none';
                }
                
                collapseBtn.addEventListener('click', function() {
                    const isCollapsed = this.dataset.collapsed === 'true';
                    
                    if (isCollapsed) {
                        // 展开所有模板
                        for (let i = 2; i < templates.length; i++) {
                            templates[i].style.display = 'block';
                        }
                        this.textContent = '折叠部分';
                        this.dataset.collapsed = 'false';
                    } else {
                        // 折叠多余的模板
                        for (let i = 2; i < templates.length; i++) {
                            templates[i].style.display = 'none';
                        }
                        this.textContent = '展开全部';
                        this.dataset.collapsed = 'true';
                    }
                });
                
                group.appendChild(collapseBtn);
            }
        });
    }
    
    // 显示所有结果
    function displayResults(data) {
        // 检查是否为整合版本
        if (data.integrated) {
            displayIntegratedResults(data);
        } else {
            // 旧版本显示方式（兼容）- 只显示故障原因
            displayFaultResults(data.fault_reason);
        }
    }
    
    // 显示故障原因结果（旧版本兼容）
    function displayFaultResults(faults) {
        if (!faults || faults.length === 0) {
            faultResults.innerHTML = '<div class="no-results">未找到相关故障原因</div>';
            return;
        }
        
        let html = '';
        faults.forEach((fault, index) => {
            const profession = fault.专业 ? `[专业：${fault.专业}]` : '';
            
            html += `
                <div class="result-item">
                    <div class="result-title">
                        <span class="title-left">故障原因记录 ${index + 1}</span>
                        ${profession ? `<span class="title-right">${escapeHtml(profession)}</span>` : ''}
                    </div>
                    <div class="result-content">
                        <div class="result-field">
                            <span class="field-label">A(类别):</span>
                            <span class="field-value">${escapeHtml(fault.A || '')}</span>
                        </div>
                        <div class="result-field">
                            <span class="field-label">B(细分一):</span>
                            <span class="field-value">${escapeHtml(fault.B || '')}</span>
                        </div>
                        <div class="result-field">
                            <span class="field-label">C(细分二):</span>
                            <span class="field-value red-text-bold">${escapeHtml(fault.C || '')}</span>
                        </div>
                        <div class="result-field">
                            <span class="field-label">D(处理措施):</span>
                            <span class="field-value red-text-bold">${escapeHtml(fault.D || '')}</span>
                        </div>
                        ${fault.实际故障原因1 ? `
                        <div class="result-field">
                            <span class="field-label">实际故障原因1:</span>
                            <span class="field-value bold-text">${escapeHtml(fault.实际故障原因1)}</span>
                        </div>` : ''}
                        ${fault.实际故障原因2 ? `
                        <div class="result-field">
                            <span class="field-label">实际故障原因2:</span>
                            <span class="field-value">${escapeHtml(fault.实际故障原因2)}</span>
                        </div>` : ''}
                        ${fault.实际故障原因3 ? `
                        <div class="result-field">
                            <span class="field-label">实际故障原因3:</span>
                            <span class="field-value">${escapeHtml(fault.实际故障原因3)}</span>
                        </div>` : ''}
                    </div>
                </div>
            `;
        });
        
        faultResults.innerHTML = html;
    }
    
    // HTML转义函数
    function escapeHtml(text) {
        if (!text) return '';
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }
    
    // 事件监听器
    searchBtn.addEventListener('click', function() {
        const keyword = searchInput.value.trim();
        search(keyword);
    });
    
    searchInput.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            const keyword = searchInput.value.trim();
            search(keyword);
        }
    });
    
    // 示例关键词按钮事件
    exampleBtns.forEach(btn => {
        btn.addEventListener('click', function() {
            const keyword = this.getAttribute('data-keyword');
            searchInput.value = keyword;
            search(keyword);
        });
    });
    
    // 初始搜索示例
    // 注释掉初始搜索，避免页面加载时自动搜索
    // search('光缆');
    
    // 添加页面加载完成日志
    console.log('故障原因查询系统前端已加载完成');
    console.log('API基础URL:', API_BASE_URL);
});