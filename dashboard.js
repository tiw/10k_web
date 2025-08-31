// 苹果公司2024财年财务数据
const appleData = {
    // 基础财务数据 (单位: 十亿美元)
    financials: {
        2023: {
            revenue: 383.29,
            grossProfit: 169.15,
            operatingIncome: 114.30,
            netIncome: 97.00,
            operatingCashFlow: 110.54,
            productRevenue: 298.09,
            servicesRevenue: 85.20
        },
        2024: {
            revenue: 391.04,
            grossProfit: 180.68,
            operatingIncome: 119.44,
            netIncome: 93.74,
            operatingCashFlow: 118.25,
            productRevenue: 296.37,
            servicesRevenue: 94.67
        }
    },
    
    // 资本配置数据
    capitalAllocation: {
        2024: {
            netIncome: 93.74,
            stockBuybacks: 94.95,
            dividends: 15.23,
            capex: 9.45
        }
    },
    
    // ROE分解数据
    roeComponents: {
        2024: {
            netMargin: 24.0,
            assetTurnover: 1.1,
            equityMultiplier: 6.0,
            roe: 157.4
        }
    }
};

// 图表配置
const chartConfig = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            position: 'top',
            labels: {
                usePointStyle: true,
                padding: 20,
                font: {
                    size: 12,
                    family: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
                }
            }
        },
        tooltip: {
            backgroundColor: 'rgba(0,0,0,0.8)',
            titleColor: 'white',
            bodyColor: 'white',
            borderColor: '#007aff',
            borderWidth: 1,
            cornerRadius: 8,
            displayColors: false
        }
    },
    scales: {
        y: {
            beginAtZero: true,
            grid: {
                color: 'rgba(0,0,0,0.1)'
            },
            ticks: {
                font: {
                    size: 11
                }
            }
        },
        x: {
            grid: {
                display: false
            },
            ticks: {
                font: {
                    size: 11
                }
            }
        }
    }
};

// 1. 价值转化漏斗图
function createValueFunnelChart() {
    const ctx = document.getElementById('valueFunnelChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['总收入', '毛利润', '营业利润', '净利润'],
            datasets: [{
                label: '2023财年',
                data: [383.29, 169.15, 114.30, 97.00],
                backgroundColor: 'rgba(102, 126, 234, 0.8)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 2
            }, {
                label: '2024财年',
                data: [391.04, 180.68, 119.44, 93.74],
                backgroundColor: 'rgba(240, 147, 251, 0.8)',
                borderColor: 'rgba(240, 147, 251, 1)',
                borderWidth: 2
            }]
        },
        options: {
            ...chartConfig,
            plugins: {
                ...chartConfig.plugins,
                title: {
                    display: true,
                    text: '价值转化漏斗 - 各环节金额对比 (十亿美元)',
                    font: {
                        size: 14,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                ...chartConfig.scales,
                y: {
                    ...chartConfig.scales.y,
                    title: {
                        display: true,
                        text: '金额 (十亿美元)'
                    }
                }
            }
        }
    });
}

// 2. 现金流与利润质量对比图
function createCashflowQualityChart() {
    const ctx = document.getElementById('cashflowQualityChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['2023财年', '2024财年'],
            datasets: [{
                label: '净利润',
                data: [97.00, 93.74],
                backgroundColor: 'rgba(245, 87, 108, 0.8)',
                borderColor: 'rgba(245, 87, 108, 1)',
                borderWidth: 2,
                yAxisID: 'y'
            }, {
                label: '经营现金流',
                data: [110.54, 118.25],
                backgroundColor: 'rgba(79, 172, 254, 0.8)',
                borderColor: 'rgba(79, 172, 254, 1)',
                borderWidth: 2,
                yAxisID: 'y'
            }, {
                label: '现金流转化率',
                data: [28.8, 30.2],
                type: 'line',
                backgroundColor: 'rgba(67, 233, 123, 0.2)',
                borderColor: 'rgba(67, 233, 123, 1)',
                borderWidth: 3,
                fill: false,
                yAxisID: 'y1',
                tension: 0.4
            }]
        },
        options: {
            ...chartConfig,
            plugins: {
                ...chartConfig.plugins,
                title: {
                    display: true,
                    text: '现金流与利润质量分析',
                    font: {
                        size: 14,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: '金额 (十亿美元)'
                    },
                    grid: {
                        color: 'rgba(0,0,0,0.1)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: '现金流转化率 (%)'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                },
                x: {
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// 3. 业务结构与发展动能分析
function createBusinessStructureChart() {
    const ctx = document.getElementById('businessStructureChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: ['2023财年', '2024财年'],
            datasets: [{
                label: '产品收入',
                data: [298.09, 296.37],
                backgroundColor: 'rgba(102, 126, 234, 0.8)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 2
            }, {
                label: '服务收入',
                data: [85.20, 94.67],
                backgroundColor: 'rgba(67, 233, 123, 0.8)',
                borderColor: 'rgba(67, 233, 123, 1)',
                borderWidth: 2
            }, {
                label: '服务收入占比',
                data: [22.2, 24.2],
                type: 'line',
                backgroundColor: 'rgba(250, 112, 154, 0.2)',
                borderColor: 'rgba(250, 112, 154, 1)',
                borderWidth: 3,
                fill: false,
                yAxisID: 'y1',
                tension: 0.4
            }]
        },
        options: {
            ...chartConfig,
            plugins: {
                ...chartConfig.plugins,
                title: {
                    display: true,
                    text: '业务结构演变 - 产品 vs 服务收入',
                    font: {
                        size: 14,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                y: {
                    type: 'linear',
                    display: true,
                    position: 'left',
                    title: {
                        display: true,
                        text: '收入 (十亿美元)'
                    },
                    stacked: true,
                    grid: {
                        color: 'rgba(0,0,0,0.1)'
                    }
                },
                y1: {
                    type: 'linear',
                    display: true,
                    position: 'right',
                    title: {
                        display: true,
                        text: '服务收入占比 (%)'
                    },
                    grid: {
                        drawOnChartArea: false,
                    },
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                },
                x: {
                    stacked: true,
                    grid: {
                        display: false
                    }
                }
            }
        }
    });
}

// 4. 资本回报与分配全景图
function createCapitalAllocationChart() {
    const ctx = document.getElementById('capitalAllocationChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['股票回购', '现金分红', '资本支出', '留存收益'],
            datasets: [{
                data: [94.95, 15.23, 9.45, -26.89], // 留存收益 = 净利润 - 分红 - 回购
                backgroundColor: [
                    'rgba(102, 126, 234, 0.8)',
                    'rgba(240, 147, 251, 0.8)',
                    'rgba(79, 172, 254, 0.8)',
                    'rgba(67, 233, 123, 0.8)'
                ],
                borderColor: [
                    'rgba(102, 126, 234, 1)',
                    'rgba(240, 147, 251, 1)',
                    'rgba(79, 172, 254, 1)',
                    'rgba(67, 233, 123, 1)'
                ],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'right',
                    labels: {
                        usePointStyle: true,
                        padding: 20,
                        font: {
                            size: 12
                        }
                    }
                },
                title: {
                    display: true,
                    text: '2024财年资本配置结构 (十亿美元)',
                    font: {
                        size: 14,
                        weight: 'bold'
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed;
                            const total = context.dataset.data.reduce((a, b) => Math.abs(a) + Math.abs(b), 0);
                            const percentage = ((Math.abs(value) / total) * 100).toFixed(1);
                            return `${label}: $${value.toFixed(1)}B (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

// 5. ROE分解分析
function createROEAnalysisChart() {
    const ctx = document.getElementById('roeAnalysisChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'radar',
        data: {
            labels: ['净利润率 (24.0%)', '资产周转率 (1.1x)', '权益乘数 (6.0x)', 'ROE (157.4%)', '行业平均ROE (15%)', '标普500平均ROE (18%)'],
            datasets: [{
                label: '苹果公司2024',
                data: [24.0, 1.1, 6.0, 157.4, 157.4, 157.4],
                backgroundColor: 'rgba(102, 126, 234, 0.2)',
                borderColor: 'rgba(102, 126, 234, 1)',
                borderWidth: 2,
                pointBackgroundColor: 'rgba(102, 126, 234, 1)',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: 'rgba(102, 126, 234, 1)'
            }, {
                label: '行业基准',
                data: [15.0, 1.2, 2.5, 15.0, 15.0, 15.0],
                backgroundColor: 'rgba(245, 87, 108, 0.2)',
                borderColor: 'rgba(245, 87, 108, 1)',
                borderWidth: 2,
                pointBackgroundColor: 'rgba(245, 87, 108, 1)',
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: 'rgba(245, 87, 108, 1)'
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'top',
                    labels: {
                        usePointStyle: true,
                        padding: 20
                    }
                },
                title: {
                    display: true,
                    text: 'ROE分解分析 - DuPont模型',
                    font: {
                        size: 14,
                        weight: 'bold'
                    }
                }
            },
            scales: {
                r: {
                    beginAtZero: true,
                    max: 160,
                    ticks: {
                        stepSize: 20
                    }
                }
            }
        }
    });
}

// 初始化所有图表
function initializeDashboard() {
    // 等待DOM加载完成
    if (document.readyState === 'loading') {
        document.addEventListener('DOMContentLoaded', function() {
            createAllCharts();
        });
    } else {
        createAllCharts();
    }
}

function createAllCharts() {
    try {
        createValueFunnelChart();
        createCashflowQualityChart();
        createBusinessStructureChart();
        createCapitalAllocationChart();
        createROEAnalysisChart();
        
        console.log('所有图表已成功创建');
    } catch (error) {
        console.error('创建图表时出错:', error);
    }
}

// 添加交互功能
function addInteractivity() {
    // 为KPI卡片添加悬停效果
    const kpiCards = document.querySelectorAll('.kpi-card');
    kpiCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
            this.style.boxShadow = '0 15px 35px rgba(0,0,0,0.2)';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
            this.style.boxShadow = 'none';
        });
    });
    
    // 为洞察卡片添加动画效果
    const insightCards = document.querySelectorAll('.insight-card, .metric-card');
    insightCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.02)';
            this.style.transition = 'transform 0.3s ease';
        });
        
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });
}

// 启动应用
initializeDashboard();

// 页面加载完成后添加交互功能
window.addEventListener('load', function() {
    addInteractivity();
    
    // 添加平滑滚动效果
    document.querySelectorAll('section').forEach((section, index) => {
        section.style.opacity = '0';
        section.style.transform = 'translateY(30px)';
        
        setTimeout(() => {
            section.style.transition = 'opacity 0.6s ease, transform 0.6s ease';
            section.style.opacity = '1';
            section.style.transform = 'translateY(0)';
        }, index * 200);
    });
});

// 响应式处理
window.addEventListener('resize', function() {
    // Chart.js会自动处理响应式，但可以在这里添加额外的响应式逻辑
    console.log('窗口大小已改变，图表将自动调整');
});