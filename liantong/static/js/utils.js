// 文件路径: liantong/static/js/utils.js

/**
 * 联通管理系统 - 前端工具库
 */

// ==================== CSRF Token 处理 ====================
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function getCSRFToken() {
    return getCookie('csrftoken') ||
           document.querySelector('[name=csrfmiddlewaretoken]')?.value;
}

// ==================== 消息提示组件（Toast）====================
const MessageUtils = {
    /**
     * 成功提示（绿色）
     */
    success(message, duration = 2000) {
        this.show(message, 'success', duration);
    },

    /**
     * 错误提示（红色）
     */
    error(message, duration = 3000) {
        this.show(message, 'danger', duration);
    },

    /**
     * 警告提示（黄色）
     */
    warning(message, duration = 2500) {
        this.show(message, 'warning', duration);
    },

    /**
     * 信息提示（蓝色）
     */
    info(message, duration = 2000) {
        this.show(message, 'info', duration);
    },

    /**
     * 显示消息的核心方法
     */
    show(message, type = 'info', duration = 2000) {
        // Bootstrap 样式映射
        const alertClass = {
            'success': 'alert-success',
            'error': 'alert-danger',
            'warning': 'alert-warning',
            'info': 'alert-info'
        };

        // 图标映射
        const iconClass = {
            'success': 'glyphicon-ok-circle',
            'error': 'glyphicon-remove-circle',
            'warning': 'glyphicon-exclamation-sign',
            'info': 'glyphicon-info-sign'
        };

        // 创建 Toast HTML
        const messageHtml = `
            <div class="alert ${alertClass[type]} alert-dismissible fade in" 
                 style="position: fixed; 
                        top: 80px; 
                        right: 20px; 
                        z-index: 9999; 
                        min-width: 300px; 
                        max-width: 500px;
                        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                        animation: slideInRight 0.3s ease-out;">
                <button type="button" class="close" data-dismiss="alert" aria-label="Close">
                    <span aria-hidden="true">&times;</span>
                </button>
                <span class="glyphicon ${iconClass[type]}" style="margin-right: 8px;"></span>
                <strong>${message}</strong>
            </div>
        `;

        // 添加到页面
        $('body').append(messageHtml);

        // 自动消失
        if (duration > 0) {
            setTimeout(() => {
                $('.alert').fadeOut(300, function() {
                    $(this).remove();
                });
            }, duration);
        }
    },

    /**
     * 确认对话框
     */
    confirm(message, onConfirm, onCancel) {
        if (confirm(message)) {
            onConfirm && onConfirm();
        } else {
            onCancel && onCancel();
        }
    }
};

// ==================== 加载状态管理 ====================
const LoadingUtils = {
    /**
     * 显示按钮加载状态
     */
    show(button, loadingText = '加载中...') {
        button.data('original-html', button.html())
              .prop('disabled', true)
              .html('<i class="fa fa-spinner fa-spin"></i> ' + loadingText);
    },

    /**
     * 恢复按钮状态
     */
    hide(button) {
        const originalHtml = button.data('original-html') || button.text();
        button.prop('disabled', false).html(originalHtml);
    }
};

// ==================== 导出全局对象 ====================
window.LiantongUtils = {
    Message: MessageUtils,
    Loading: LoadingUtils
};

// 添加动画样式
const style = document.createElement('style');
style.textContent = `
    @keyframes slideInRight {
        from {
            transform: translateX(100%);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }
`;
document.head.appendChild(style);

console.log('✅ LiantongUtils 已加载 - Toast 通知系统就绪');
