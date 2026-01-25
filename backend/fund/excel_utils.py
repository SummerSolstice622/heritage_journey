"""
基金数据导出工具
支持将基金列表导出为 Excel 文件
"""
import io
from datetime import datetime
from typing import Any, Dict, List, Optional

try:
    import openpyxl
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    openpyxl = None


class FundExcelExporter:
    """基金数据导出器"""

    # 表头配置
    HEADERS = [
        ("code", "基金代码", 15),
        ("name", "基金名称", 35),
        ("fund_type", "基金类型", 10),
        ("index_name", "跟踪指数", 20),
        ("category", "类别", 8),
        ("currency", "份额货币", 10),
        ("fund_rate", "费率", 10),
        ("last_nav", "最新净值", 12),
        ("last_nav_date", "更新日期", 12),
        ("return_1y", "近1年", 10),
        ("return_6m", "近6月", 10),
        ("return_3m", "近3月", 10),
        ("return_1m", "近1月", 10),
    ]

    # 样式配置
    HEADER_FILL = PatternFill(start_color="667eea", end_color="667eea", fill_type="solid")
    HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
    BORDER = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )
    ALIGNMENT = Alignment(horizontal="center", vertical="center")

    # 正负收益颜色
    POSITIVE_FILL = PatternFill(start_color="e6fffa", end_color="e6fffa", fill_type="solid")
    NEGATIVE_FILL = PatternFill(start_color="fff5f5", end_color="fff5f5", fill_type="solid")

    @classmethod
    def format_fund_data(cls, fund: Dict[str, Any]) -> Dict[str, Any]:
        """
        格式化单条基金数据

        Args:
            fund: 基金数据字典

        Returns:
            格式化后的数据
        """
        returns = fund.get("returns", {})

        return {
            "code": fund.get("code", ""),
            "name": fund.get("name", ""),
            "fund_type": fund.get("fund_type", ""),
            "index_name": fund.get("index_name", ""),
            "category": fund.get("category", ""),
            "currency": fund.get("currency", ""),
            "fund_rate": cls.format_number(fund.get("fund_rate"), 4) if fund.get("fund_rate") is not None else "-",
            "last_nav": cls.format_number(fund.get("last_nav")),
            "last_nav_date": fund.get("last_nav_date", ""),
            "return_1y": cls.format_return(returns.get("1y")),
            "return_6m": cls.format_return(returns.get("6m")),
            "return_3m": cls.format_return(returns.get("3m")),
            "return_1m": cls.format_return(returns.get("1m")),
        }

    @staticmethod
    def format_number(value: Optional[float], decimals: int = 4) -> str:
        """格式化数字"""
        if value is None:
            return "-"
        return f"{value:.{decimals}f}"

    @staticmethod
    def format_return(return_data) -> str:
        """格式化收益率"""
        if return_data is None:
            return "-"
        # return_data 可以是数字（直接收益率）或字典
        if isinstance(return_data, dict):
            value = return_data.get("return")
        else:
            value = return_data
        if value is None:
            return "-"
        return f"{value:+.2f}%"

    @classmethod
    def export_to_bytes(cls, funds: List[Dict[str, Any]], title: str = "基金列表") -> bytes:
        """
        导出基金数据为 Excel 字节流

        Args:
            funds: 基金数据列表
            title: 表格标题

        Returns:
            Excel 文件字节流
        """
        if not openpyxl:
            raise ImportError("openpyxl is required for Excel export")

        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = title

        # 设置列名
        for col_idx, (key, header, width) in enumerate(cls.HEADERS, 1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = cls.HEADER_FONT
            cell.fill = cls.HEADER_FILL
            cell.alignment = cls.ALIGNMENT
            cell.border = cls.BORDER
            ws.column_dimensions[get_column_letter(col_idx)].width = width

        # 填充数据
        for row_idx, fund in enumerate(funds, 2):
            data = cls.format_fund_data(fund)
            for col_idx, (key, _, _) in enumerate(cls.HEADERS, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=data.get(key, ""))
                cell.alignment = cls.ALIGNMENT
                cell.border = cls.BORDER

                # 为收益率列添加颜色
                if key.startswith("return_"):
                    value = data.get(key, "")
                    if value and value.startswith("+"):
                        cell.fill = cls.POSITIVE_FILL
                    elif value and value.startswith("-"):
                        cell.fill = cls.NEGATIVE_FILL

        # 保存到字节流
        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)
        return buffer.getvalue()

    @classmethod
    def export_to_file(cls, funds: List[Dict[str, Any]], filepath: str):
        """
        导出基金数据到 Excel 文件

        Args:
            funds: 基金数据列表
            filepath: 输出文件路径
        """
        data = cls.export_to_bytes(funds)
        with open(filepath, "wb") as f:
            f.write(data)

    @classmethod
    def generate_export_filename(cls, extension: str = "xlsx") -> str:
        """生成导出文件名"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"fund_list_{timestamp}.{extension}"


def export_funds_to_excel(funds: List[Dict[str, Any]], filepath: Optional[str] = None) -> Optional[bytes]:
    """
    便捷导出函数

    Args:
        funds: 基金数据列表
        filepath: 可选的输出文件路径

    Returns:
        如果 filepath 为 None，返回字节流；否则返回 None
    """
    exporter = FundExcelExporter

    if filepath:
        exporter.export_to_file(funds, filepath)
        return None
    else:
        return exporter.export_to_bytes(funds)
