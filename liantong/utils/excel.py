import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from io import BytesIO
from datetime import datetime


def export_users_to_excel(queryset):
    """导出用户数据到Excel"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '用户列表'

    # 表头样式
    header_font = Font(bold=True, color='FFFFFF', size=12)
    header_fill = PatternFill(start_color='667eea', end_color='667eea', fill_type='solid')
    header_alignment = Alignment(horizontal='center', vertical='center')

    # 表头
    headers = ['姓名', '手机号', '身份证号', '套餐', '营业厅', '余额', '状态', '开户时间']
    ws.append(headers)

    # 设置表头样式
    for cell in ws[1]:
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment

    # 数据
    for user in queryset:
        ws.append([
            user.name,
            f'\t{user.phone}',  # 防止Excel科学计数法
            f'\t{user.id_card}',
            user.package.name,
            user.store.name,
            user.balance,
            user.get_status_display(),
            user.opening_data.strftime('%Y-%m-%d') if user.opening_data else ''
        ])

    # 自动调整列宽
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 30)
        ws.column_dimensions[column_letter].width = adjusted_width

    # 保存为字节流
    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output


def export_bills_to_excel(queryset):
    """导出账单数据到Excel"""
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = '账单列表'

    # 表头
    headers = ['用户姓名', '手机号', '账单月份', '金额', '状态', '创建时间']
    ws.append(headers)

    # 数据
    for bill in queryset:
        ws.append([
            bill.user.name,
            f'\t{bill.user.phone}',
            bill.month,
            bill.money,
            bill.get_status_display(),
            bill.created_at.strftime('%Y-%m-%d %H:%M:%S') if bill.created_at else ''
        ])

    output = BytesIO()
    wb.save(output)
    output.seek(0)
    return output
