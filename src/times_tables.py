import flet as ft
from fpdf import FPDF


def draw_table_page(pdf, x_vals, y_vals, title_text, show_answers=True):
    """Draws a single full-page table with font size scaled to fit the cells."""
    pdf.add_page()

    header_height = 10
    pdf.set_font("Helvetica", style="B", size=14)
    pdf.cell(0, header_height, title_text, align="C",
             new_x="LMARGIN", new_y="NEXT")

    usable_width = pdf.epw
    usable_height = pdf.eph - header_height

    total_cols = len(x_vals) + 1
    total_rows = len(y_vals) + 1

    col_width = usable_width / total_cols
    row_height = usable_height / total_rows

    # 1. Find the longest text string that will appear in any cell
    all_values = [str(x) for x in x_vals] + [str(y) for y in y_vals]
    if show_answers:
        all_values.extend(str(x * y) for x in x_vals for y in y_vals)
    longest_text = max(all_values, key=len)

    # 2. Calculate max font size based on cell height (1 mm ≈ 2.835 pt; 75% leaves clean vertical padding)
    max_height_pt = (row_height * 0.75) * 2.83465

    # 3. Calculate max font size based on cell width (82% leaves clean horizontal padding)
    pdf.set_font("Helvetica", style="B", size=10)
    width_at_10pt = pdf.get_string_width(longest_text)
    max_width_pt = ((col_width * 0.82) / width_at_10pt) * \
        10 if width_at_10pt > 0 else max_height_pt

    # Use the smaller of the two limits so text never clips on either axis
    font_size = max(4, min(max_height_pt, max_width_pt))

    # --- Draw Top Header Row ---
    pdf.set_fill_color(200, 220, 255)
    pdf.set_font("Helvetica", style="B", size=font_size)
    pdf.cell(col_width, row_height, "X", border=1, align="C", fill=True)

    pdf.set_fill_color(230, 230, 230)
    for x in x_vals:
        pdf.cell(col_width, row_height, str(x), border=1, align="C", fill=True)
    pdf.ln(row_height)

    # --- Draw Data Rows ---
    for y in y_vals:
        pdf.set_fill_color(230, 230, 230)
        pdf.set_font("Helvetica", style="B", size=font_size)
        pdf.cell(col_width, row_height, str(y), border=1, align="C", fill=True)

        pdf.set_fill_color(255, 255, 255)
        pdf.set_font("Helvetica", style="", size=font_size)
        for x in x_vals:
            cell_text = str(x * y) if show_answers else ""
            pdf.cell(col_width, row_height, cell_text,
                     border=1, align="C", fill=True)
        pdf.ln(row_height)


def build_pdf_bytes(start_x, end_x, start_y, end_y, orientation) -> bytes:
    """Creates a 2-page PDF in memory and returns raw bytes (ideal for mobile & desktop)."""
    x_vals = list(range(start_x, end_x + 1))
    y_vals = list(range(start_y, end_y + 1))

    pdf = FPDF(orientation=orientation, unit="mm", format="A4")
    pdf.set_margins(left=10, top=10, right=10)
    pdf.set_auto_page_break(auto=False)

    range_label = f"X: {start_x}-{end_x} | Y: {start_y}-{end_y}"

    draw_table_page(
        pdf,
        x_vals,
        y_vals,
        title_text=f"Multiplication Worksheet ({range_label})",
        show_answers=False,
    )
    draw_table_page(
        pdf,
        x_vals,
        y_vals,
        title_text=f"Multiplication Answer Key ({range_label})",
        show_answers=True,
    )

    return bytes(pdf.output())


async def main(page: ft.Page):
    page.title = "Times Table Generator"
    page.window.icon = "icon.png"
    page.window.width = 400
    page.window.height = 780
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0

    # Lock mobile device screen to upright portrait orientation
    if page.platform.is_mobile():
        await page.set_allowed_device_orientations([ft.DeviceOrientation.PORTRAIT_UP])

    def show_message(text: str, is_error: bool = False):
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(text, color=ft.Colors.WHITE),
                bgcolor=ft.Colors.RED_700 if is_error else ft.Colors.GREEN_700,
            )
        )

    def get_validated_ranges():
        fields = [start_x_field.value, end_x_field.value,
                  start_y_field.value, end_y_field.value]
        if any(val in ("", "-") for val in fields):
            show_message(
                "Enter a valid whole number in all four fields.", is_error=True)
            return None

        try:
            start_x = int(start_x_field.value)
            end_x = int(end_x_field.value)
            start_y = int(start_y_field.value)
            end_y = int(end_y_field.value)

            if start_x > end_x or start_y > end_y:
                raise ValueError("Start must be less than or equal to End.")

            cols_count = (end_x - start_x) + 1
            rows_count = (end_y - start_y) + 1

            if cols_count > 50 or rows_count > 50:
                raise ValueError(
                    "Keep the total span (End - Start) at 50 or below.")

            return start_x, end_x, start_y, end_y
        except ValueError as e:
            show_message(f"Invalid Input: {e}", is_error=True)
            return None

    # --- Mobile-Friendly Portrait Input Controls ---
    int_filter = ft.InputFilter(
        allow=True, regex_string=r"^-?\d*$", replacement_string="")

    start_x_field = ft.TextField(
        label="Start X",
        value="1",
        expand=True,
        text_align=ft.TextAlign.CENTER,
        input_filter=int_filter,
        keyboard_type=ft.KeyboardType.NUMBER,
    )
    end_x_field = ft.TextField(
        label="End X",
        value="12",
        expand=True,
        text_align=ft.TextAlign.CENTER,
        input_filter=int_filter,
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    start_y_field = ft.TextField(
        label="Start Y",
        value="1",
        expand=True,
        text_align=ft.TextAlign.CENTER,
        input_filter=int_filter,
        keyboard_type=ft.KeyboardType.NUMBER,
    )
    end_y_field = ft.TextField(
        label="End Y",
        value="12",
        expand=True,
        text_align=ft.TextAlign.CENTER,
        input_filter=int_filter,
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    orientation_selector = ft.SegmentedButton(
        selected={"P"},
        allow_multiple_selection=False,
        allow_empty_selection=False,
        segments=[
            ft.Segment(value="P", label=ft.Text("Portrait PDF"),
                       icon=ft.Icons.STAY_CURRENT_PORTRAIT),
            ft.Segment(value="L", label=ft.Text("Landscape PDF"),
                       icon=ft.Icons.STAY_CURRENT_LANDSCAPE),
        ],
    )

    # --- Export Action (Shared by Home & Preview Views) ---
    async def on_export(e):
        ranges = get_validated_ranges()
        if not ranges:
            return
        start_x, end_x, start_y, end_y = ranges
        pdf_orientation = next(iter(orientation_selector.selected))

        default_name = f"times_table_X{start_x}-{end_x}_Y{start_y}-{end_y}.pdf"

        try:
            pdf_bytes = build_pdf_bytes(
                start_x, end_x, start_y, end_y, pdf_orientation)
            saved_path = await ft.FilePicker().save_file(
                dialog_title="Save 2-Page Times Table PDF",
                file_name=default_name,
                src_bytes=pdf_bytes,
                allowed_extensions=["pdf"],
            )
            if saved_path:
                show_message("Saved 2-page PDF!")
        except Exception as ex:
            show_message(f"Failed to export PDF: {ex}", is_error=True)

    # --- Navigation & Separate Preview Page ---
    async def open_preview_page(e):
        ranges = get_validated_ranges()
        if not ranges:
            return
        await page.push_route("/preview")

    async def go_home(e):
        await page.push_route("/")

    def build_preview_grid(start_x, end_x, start_y, end_y):
        x_vals = list(range(start_x, end_x + 1))
        y_vals = list(range(start_y, end_y + 1))

        def make_cell(text, bg_color, is_bold=False):
            return ft.Container(
                content=ft.Text(
                    str(text),
                    weight=ft.FontWeight.BOLD if is_bold else ft.FontWeight.NORMAL,
                    size=13,
                ),
                width=50,
                height=38,
                alignment=ft.Alignment.CENTER,
                bgcolor=bg_color,
                border=ft.Border.all(1, ft.Colors.GREY_400),
            )

        rows = []
        header_cells = [make_cell("X", ft.Colors.BLUE_100, is_bold=True)]
        header_cells.extend(make_cell(x, ft.Colors.GREY_200,
                            is_bold=True) for x in x_vals)
        rows.append(ft.Row(controls=header_cells, spacing=0))

        for y in y_vals:
            row_cells = [make_cell(y, ft.Colors.GREY_200, is_bold=True)]
            row_cells.extend(make_cell(x * y, ft.Colors.WHITE) for x in x_vals)
            rows.append(ft.Row(controls=row_cells, spacing=0))

        return ft.Column(
            expand=True,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.Row(
                    scroll=ft.ScrollMode.AUTO,
                    controls=[ft.Column(controls=rows, spacing=0)],
                )
            ],
        )

    def route_change(e=None):
        page.views.clear()

        home_view = ft.View(
            route="/",
            appbar=ft.AppBar(
                title=ft.Text("Times Table Generator"),
                bgcolor=ft.Colors.BLUE_50,
            ),
            padding=16,
            scroll=ft.ScrollMode.AUTO,
            controls=[
                ft.SafeArea(
                    content=ft.Column(
                        spacing=18,
                        controls=[
                            ft.Card(
                                content=ft.Container(
                                    padding=16,
                                    content=ft.Column(
                                        spacing=12,
                                        controls=[
                                            ft.Text(
                                                "Columns (X Range)", size=16, weight=ft.FontWeight.BOLD),
                                            ft.Row(spacing=12, controls=[
                                                   start_x_field, end_x_field]),
                                        ],
                                    ),
                                )
                            ),
                            ft.Card(
                                content=ft.Container(
                                    padding=16,
                                    content=ft.Column(
                                        spacing=12,
                                        controls=[
                                            ft.Text("Rows (Y Range)", size=16,
                                                    weight=ft.FontWeight.BOLD),
                                            ft.Row(spacing=12, controls=[
                                                   start_y_field, end_y_field]),
                                        ],
                                    ),
                                )
                            ),
                            ft.Card(
                                content=ft.Container(
                                    padding=16,
                                    content=ft.Column(
                                        spacing=12,
                                        controls=[
                                            ft.Text(
                                                "PDF Page Orientation", size=16, weight=ft.FontWeight.BOLD),
                                            ft.Row(
                                                alignment=ft.MainAxisAlignment.CENTER,
                                                controls=[
                                                    orientation_selector],
                                            ),
                                        ],
                                    ),
                                )
                            ),
                            ft.Column(
                                spacing=12,
                                controls=[
                                    ft.OutlinedButton(
                                        content="Preview Table",
                                        icon=ft.Icons.GRID_ON,
                                        height=50,
                                        width=float("inf"),
                                        on_click=open_preview_page,
                                    ),
                                    ft.FilledButton(
                                        content="Export 2-Page PDF",
                                        icon=ft.Icons.PICTURE_AS_PDF,
                                        height=50,
                                        width=float("inf"),
                                        on_click=on_export,
                                    ),
                                ],
                            ),
                        ],
                    )
                )
            ],
        )
        page.views.append(home_view)

        if page.route == "/preview":
            ranges = get_validated_ranges()
            if ranges:
                start_x, end_x, start_y, end_y = ranges
                preview_view = ft.View(
                    route="/preview",
                    appbar=ft.AppBar(
                        leading=ft.IconButton(
                            icon=ft.Icons.ARROW_BACK,
                            tooltip="Back to Settings",
                            on_click=go_home,
                        ),
                        title=ft.Text(
                            f"Preview ({start_x}-{end_x} × {start_y}-{end_y})"),
                        bgcolor=ft.Colors.BLUE_50,
                        actions=[
                            ft.IconButton(
                                icon=ft.Icons.PICTURE_AS_PDF,
                                tooltip="Export PDF",
                                on_click=on_export,
                            )
                        ],
                    ),
                    padding=12,
                    controls=[
                        ft.SafeArea(
                            expand=True,
                            content=ft.Column(
                                expand=True,
                                spacing=10,
                                controls=[
                                    ft.Text(
                                        "Swipe horizontally and vertically to inspect answers:",
                                        size=13,
                                        color=ft.Colors.GREY_700,
                                    ),
                                    build_preview_grid(
                                        start_x, end_x, start_y, end_y),
                                    ft.FilledButton(
                                        content="Export 2-Page PDF",
                                        icon=ft.Icons.PICTURE_AS_PDF,
                                        height=48,
                                        width=float("inf"),
                                        on_click=on_export,
                                    ),
                                ],
                            ),
                        )
                    ],
                )
                page.views.append(preview_view)

        page.update()

    async def view_pop(e: ft.ViewPopEvent):
        if e.view is not None and e.view in page.views:
            page.views.remove(e.view)
        top_view = page.views[-1]
        await page.push_route(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()


def run():
    """Entry point for `uv run main` and `uv run times-tables`."""
    ft.run(main)


if __name__ == "__main__":
    run()
