import io
from datetime import UTC, datetime, timedelta
from typing import Any, Dict, List

import xlsxwriter

from app.core.config import settings
from app.core.yandex_client import YandexDiskClient

SECONDS_PER_MINUTE = 60
MINUTES_PER_HOUR = 60
HOURS_PER_DAY = 24
MINUTES_PER_DAY = HOURS_PER_DAY * MINUTES_PER_HOUR

WORKSHEET_NAME = 'Отчет'
TITLE_RANGE = 'A1:C1'
HEADER_ROW = 1
FIRST_DATA_ROW = 2

COLUMN_HEADERS = ('Название проекта', 'Время сбора', 'Описание')
COLUMN_NAME = 0
COLUMN_TIME = 1
COLUMN_DESCRIPTION = 2

COLUMN_WIDTHS = {
    'A:A': 30,
    'B:B': 20,
    'C:C': 50,
}

TITLE_FORMAT = {'bold': True, 'font_size': 14}
HEADER_FORMAT = {
    'bold': True,
    'bg_color': '#2F75B5',
    'font_color': 'white',
    'border': 1,
    'align': 'center',
}
CELL_FORMAT = {'border': 1, 'align': 'center'}
TOTAL_FORMAT = {'bold': True, 'border': 1}


def format_time_delta(delta: timedelta) -> str:
    total_minutes = int(delta.total_seconds() // SECONDS_PER_MINUTE)
    days, remainder = divmod(total_minutes, MINUTES_PER_DAY)
    hours, minutes = divmod(remainder, MINUTES_PER_HOUR)

    if days:
        return f'{days} дн. {hours} ч.'
    return f'{hours} ч. {minutes} мин.'


async def create_simple_report(
        projects: List[Dict[str, Any]],
        yandex_client: YandexDiskClient
) -> str:
    now_date_time = datetime.now(UTC).strftime(settings.report_format)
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
    with xlsxwriter.Workbook(output) as workbook:
        worksheet = workbook.add_worksheet(WORKSHEET_NAME)

        title_format = workbook.add_format(TITLE_FORMAT)
        header_format = workbook.add_format(HEADER_FORMAT)
        cell_format = workbook.add_format(CELL_FORMAT)
        total_format = workbook.add_format(TOTAL_FORMAT)

        worksheet.merge_range(
            TITLE_RANGE, f'Отчет от {now_date_time}', title_format
        )

        for col, header in enumerate(COLUMN_HEADERS):
            worksheet.write(HEADER_ROW, col, header, header_format)

        row = FIRST_DATA_ROW
        for project in projects:
            worksheet.write(row, COLUMN_NAME, project['name'], cell_format)
            worksheet.write(
                row,
                COLUMN_TIME,
                format_time_delta(project['time']),
                cell_format,
            )
            worksheet.write(
                row, COLUMN_DESCRIPTION, project['description'], cell_format
            )
            row += 1

        worksheet.merge_range(
            f'A{row + 1}:C{row + 1}',
            f'Всего проектов: {len(projects)}',
            total_format,
        )

        for column_range, width in COLUMN_WIDTHS.items():
            worksheet.set_column(column_range, width)

    output.seek(0)
    await yandex_client.upload_file(upload_url, output.getvalue())

    return await yandex_client.publish_file(file_path)
