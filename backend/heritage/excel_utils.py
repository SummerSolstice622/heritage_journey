"""
工具层 - Excel解析工具
职责：封装通用工具函数，解耦业务逻辑
"""

# pyright: reportAttributeAccessIssue=false
from typing import Any, Dict, List, Tuple

import openpyxl
from openpyxl.worksheet.worksheet import Worksheet

from ..heritage.models import WorldHeritage

# Excel 必须包含的列
REQUIRED_COLUMNS = [
    "unique_number",
    "name_en",
    "short_description_en",
    "states_name_en",
    "category_short",
    "date_inscribed",
    "longitude",
    "latitude",
    "criteria_txt",
]

# 与数据库字段的映射
COLUMN_MAP = {
    "unique_number": "unique_number",
    "name_en": "name_en",
    "name_zh": "name_zh",
    "short_description_en": "short_description_en",
    "short_description_zh": "short_description_zh",
    "states_name_en": "country_en",
    "states_name_zh": "country_zh",
    "category_short": "category",
    "date_inscribed": "date_inscribed",
    "longitude": "longitude",
    "latitude": "latitude",
    "area_hectares": "area_hectares",
    "criteria_txt": "criteria_txt",
    "danger": "danger",
    "transboundary": "transboundary",
    "secondary_dates": "secondary_dates",
    "date_end": "date_end",
    "danger_list": "danger_list",
}


class ExcelParseResult:
    """Excel解析结果"""

    def __init__(
        self,
        is_valid: bool,
        missing_columns: List[str],
        total_rows: int,
        valid_heritages: List[WorldHeritage],
        errors: List[str] = [],
    ):
        self.is_valid = is_valid
        self.missing_columns = missing_columns
        self.total_rows = total_rows
        self.valid_heritages = valid_heritages
        self.errors = errors


def parse_heritage_excel(excel_path: str) -> ExcelParseResult:
    """
    解析Excel文件，转换为WorldHeritage列表

    Args:
        excel_path: Excel文件路径

    Returns:
        ExcelParseResult: 包含验证结果和解析数据
    """
    try:
        wb = openpyxl.load_workbook(excel_path)
        ws: Worksheet | None = wb.active
    except Exception as e:
        return ExcelParseResult(
            is_valid=False,
            missing_columns=[],
            total_rows=0,
            valid_heritages=[],
            errors=[f"无法打开文件: {str(e)}"],
        )

    if ws is None:
        return ExcelParseResult(
            is_valid=False,
            missing_columns=[],
            total_rows=0,
            valid_heritages=[],
            errors=["Excel文件没有活动工作表"],
        )

    # 读取表头
    headers: Dict[str, int] = {}
    first_row = ws[1]
    if first_row is not None:
        for col_idx, cell in enumerate(first_row, 1):
            if cell.value:
                headers[str(cell.value)] = col_idx

    # 验证必需列
    missing = [col for col in REQUIRED_COLUMNS if col not in headers]
    if missing:
        return ExcelParseResult(
            is_valid=False,
            missing_columns=missing,
            total_rows=0,
            valid_heritages=[],
            errors=[f'缺少必需列: {", ".join(missing)}'],
        )

    # 解析数据
    valid_heritages: List[WorldHeritage] = []
    errors: List[str] = []
    total_rows = 0

    for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
        if row is None:
            continue

        unique_number = (
            row[headers["unique_number"] - 1]
            if headers["unique_number"] - 1 < len(row)
            else None
        )
        if not unique_number:
            continue  # 跳过空行

        total_rows += 1

        try:
            heritage = _row_to_heritage(row, headers)
            valid_heritages.append(heritage)
        except Exception as e:
            errors.append(f"行 {row_idx}: {str(e)}")

    wb.close()

    return ExcelParseResult(
        is_valid=True,
        missing_columns=[],
        total_rows=total_rows,
        valid_heritages=valid_heritages,
        errors=errors,
    )


def _row_to_heritage(row: Tuple, headers: Dict[str, int]) -> WorldHeritage:
    """将Excel行转换为WorldHeritage实例"""
    site_data = {}
    for excel_col, db_field in COLUMN_MAP.items():
        if excel_col in headers:
            value = row[headers[excel_col] - 1]
            # 类型转换
            if db_field in ("danger", "transboundary"):
                value = int(value) if value else 0
            elif db_field == "date_end":
                value = int(value) if value else None
            elif db_field in (
                "date_inscribed",
                "longitude",
                "latitude",
                "area_hectares",
            ):
                try:
                    value = float(value) if value else 0.0
                except (ValueError, TypeError):
                    value = 0.0
            site_data[db_field] = value

    return WorldHeritage.from_dict(site_data)


def validate_heritage_data(data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    校验遗产数据合法性

    Args:
        data: 遗产数据字典

    Returns:
        (是否合法, 错误列表)
    """
    errors = []

    # 必需字段
    if not data.get("unique_number"):
        errors.append("缺少unique_number")

    if not data.get("name_en"):
        errors.append("缺少name_en")

    if not data.get("category"):
        errors.append("缺少category")

    # 数值范围校验
    if data.get("date_inscribed") and data["date_inscribed"] < 1978:
        errors.append("date_inscribed不能小于1978年")

    if data.get("danger") and data["danger"] not in (0, 1):
        errors.append("danger必须是0或1")

    return len(errors) == 0, errors


def compare_heritage(old: WorldHeritage, new: WorldHeritage) -> Dict[str, Any]:
    """
    比较两条遗产记录，返回差异

    Args:
        old: 旧记录
        new: 新记录

    Returns:
        {'changed_fields': [...], 'old_values': {...}, 'new_values': {...}}
    """
    # 坐标字段使用 10 位小数精度（DOUBLE PRECISION 足够）
    COORD_FIELDS = {"longitude", "latitude"}
    COORD_PRECISION = 10
    # 面积字段使用 2 位小数精度
    AREA_FIELDS = {"area_hectares"}
    AREA_PRECISION = 2

    def normalize_value(value, field_name: str):
        """标准化值，处理 None 与空字符串等价、浮点数精度等问题"""
        # 字符串字段：None 与 '' 视为等价
        if value is None:
            return ""
        if isinstance(value, str):
            return value.strip()
        # 浮点数：根据字段类型使用不同精度
        if isinstance(value, float):
            if field_name in COORD_FIELDS:
                return round(value, COORD_PRECISION)
            if field_name in AREA_FIELDS:
                return round(value, AREA_PRECISION)
            return value
        return value

    changes = {}
    old_dict = old.to_dict()
    new_dict = new.to_dict()

    for key in new_dict:
        if key in ("id", "created_at"):  # 忽略字段
            continue
        old_val = normalize_value(old_dict.get(key), key)
        new_val = normalize_value(new_dict.get(key), key)
        if old_val != new_val:
            changes[key] = new_dict.get(key)

    return {
        "changed_fields": list(changes.keys()),
        "old_values": {k: old_dict.get(k) for k in changes},
        "new_values": changes,
    }


def export_heritage_to_xlsx(
    heritages: List[WorldHeritage], visit_dates: Dict[int, str], output_path: str
):
    """
    导出遗产列表到Excel文件

    Args:
        heritages: 遗产列表
        visit_dates: 访问日期字典 {unique_number: visit_date}
        output_path: 输出文件路径
    """
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    ws: Worksheet | None = wb.active
    if ws is None:
        raise ValueError("无法创建工作表")

    ws.title = "World Heritage Sites"

    # 按列入年份从早到晚排序
    sorted_heritages = sorted(heritages, key=lambda h: h.date_inscribed or 0)

    # 定义表头
    headers = ["国家", "名称", "列入年份", "到访日期", "遗产类型", "是否濒危"]

    # 定义样式
    header_font = Font(bold=True, color="FFFFFF", size=11)  # type: ignore
    header_fill = PatternFill(start_color="4F81BD", end_color="4F81BD", fill_type="solid")  # type: ignore
    header_alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)  # type: ignore

    cell_alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)  # type: ignore
    date_alignment = Alignment(horizontal="center", vertical="center")  # type: ignore

    thin_border = Border(  # type: ignore
        left=Side(style="thin", color="CCCCCC"),  # type: ignore
        right=Side(style="thin", color="CCCCCC"),  # type: ignore
        top=Side(style="thin", color="CCCCCC"),  # type: ignore
        bottom=Side(style="thin", color="CCCCCC"),  # type: ignore
    )

    # 写入表头
    for col_idx, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=header)  # type: ignore
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
        cell.border = thin_border

    # 写入数据
    category_map = {"C": "文化遗产", "N": "自然遗产", "C/N": "混合遗产"}
    for row_idx, heritage in enumerate(sorted_heritages, 2):
        # 国家
        cell = ws.cell(row=row_idx, column=1, value=heritage.country_zh or heritage.country_en)  # type: ignore
        cell.alignment = cell_alignment
        cell.border = thin_border

        # 名称
        cell = ws.cell(row=row_idx, column=2, value=heritage.name_zh or heritage.name_en)  # type: ignore
        cell.alignment = cell_alignment
        cell.border = thin_border

        # 列入年份
        cell = ws.cell(row=row_idx, column=3, value=heritage.date_inscribed)  # type: ignore
        cell.alignment = date_alignment
        cell.border = thin_border

        # 到访日期
        visit_date = visit_dates.get(heritage.unique_number)
        cell = ws.cell(row=row_idx, column=4, value=visit_date)  # type: ignore
        cell.alignment = date_alignment
        cell.border = thin_border

        # 遗产类型
        cell = ws.cell(row=row_idx, column=5, value=category_map.get(heritage.category, heritage.category))  # type: ignore
        cell.alignment = date_alignment
        cell.border = thin_border

        # 是否濒危
        cell = ws.cell(row=row_idx, column=6, value="是" if heritage.danger else "否")  # type: ignore
        cell.alignment = date_alignment
        cell.border = thin_border

    # 自动调整列宽
    for col_idx in range(1, len(headers) + 1):
        max_length = 0
        column_letter = get_column_letter(col_idx)

        # 检查表头
        header_cell = ws.cell(row=1, column=col_idx)  # type: ignore
        header_length = len(str(header_cell.value or ""))
        max_length = max(max_length, header_length)

        # 检查数据列
        for row_idx in range(2, len(sorted_heritages) + 2):
            cell = ws.cell(row=row_idx, column=col_idx)  # type: ignore
            cell_length = len(str(cell.value or ""))
            max_length = max(max_length, cell_length)

        # 设置列宽（留一些余量）
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width  # type: ignore

    # 设置冻结首行
    ws.freeze_panes = "A2"  # type: ignore

    wb.save(output_path)  # type: ignore
    wb.close()  # 确保正确关闭工作簿
