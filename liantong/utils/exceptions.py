from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status
import logging

logger = logging.getLogger('liantong')


def custom_exception_handler(exc, context):
    """自定义异常处理"""
    # 先调用默认的异常处理
    response = exception_handler(exc, context)

    # 如果response是None，说明是未处理的异常
    if response is None:
        logger.error(f"未处理的异常: {str(exc)}", exc_info=True)
        return Response(
            {'status': 'error', 'message': '服务器内部错误'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

    # 自定义响应格式
    custom_response_data = {
        'status': 'error',
        'code': response.status_code,
        'message': response.data.get('detail', '请求失败') if isinstance(response.data, dict) else response.data
    }

    # 记录错误日志
    logger.error(f"API错误: {context['request'].method} {context['request'].path} - {custom_response_data}")

    return Response(custom_response_data, status=response.status_code)
