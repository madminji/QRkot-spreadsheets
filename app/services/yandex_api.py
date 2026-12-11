import io
from datetime import datetime, timedelta
from typing import Any, Dict, List

import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient

COLUMN_HEADERS = ('Название проекта', 'Время сбора', 'Описание')


def format_time_delta(delta: timedelta) -> str:
    total_minutes = int(delta.total_seconds() // 60)
    days, remainder = divmod(total_minutes, 24 * 60)
    hours, minutes = divmod(remainder, 60)

    if days:
        return f'{days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'


async def create_simple_report(
        projects: List[Dict[str, Any]],
        yandex_client: YandexDiskClient
) -> str:
    now_date_time = datetime.now().strftime(settings.report_format)
    safe_filename = (
        f'Отчет_{now_date_time}'
        .replace(':', '-')
        .replace(' ', '_')
        .replace('/', '-')
    )

    upload_url, file_path = await yandex_client.create_excel_file(
        safe_filename
    )

    output = io.BytesIO()
    workbook = xlsxwriter.Workbook(output)
    worksheet = workbook.add_worksheet('Отчет')

    title_format = workbook.add_format({'bold': True, 'font_size': 14})
    header_format = workbook.add_format({
        'bold': True,
        'bg_color': '#2F75B5',
        'font_color': 'white',
        'border': 1,
        'align': 'center'
    })
    cell_format = workbook.add_format({'border': 1, 'align': 'center'})
    total_format = workbook.add_format({'bold': True, 'border': 1})

    worksheet.merge_range('A1:C1', f'Отчет от {now_date_time}', title_format)

    for col, header in enumerate(COLUMN_HEADERS):
        worksheet.write(1, col, header, header_format)

    row = 2
    for project in projects:
        worksheet.write(row, 0, project['name'], cell_format)
        worksheet.write(
            row, 1, format_time_delta(project['time']), cell_format
        )
        worksheet.write(row, 2, project['description'], cell_format)
        row += 1

    worksheet.merge_range(
        f'A{row + 1}:C{row + 1}',
        f'Всего проектов: {len(projects)}',
        total_format,
    )

    worksheet.set_column('A:A', 30)
    worksheet.set_column('B:B', 20)
    worksheet.set_column('C:C', 50)

    workbook.close()
    output.seek(0)

    await yandex_client.upload_file(upload_url, output.getvalue())

    return await yandex_client.publish_file(file_path)
