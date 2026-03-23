"""
مولد التقارير PDF - يستخدم fpdf2 المتوافق مع Android
"""
import os
from datetime import datetime


def generate_report_pdf(data, report_type, institution_name, logo_path=None, output_path=None):
    """توليد تقرير PDF باستخدام fpdf2"""
    try:
        from fpdf import FPDF
        import arabic_reshaper
        from bidi.algorithm import get_display

        font_path = os.path.join(os.path.dirname(__file__), '..', 'fonts', 'Cairo.ttf')

        def ar(text):
            """معالجة النص العربي"""
            try:
                reshaped = arabic_reshaper.reshape(str(text))
                return get_display(reshaped)
            except Exception:
                return str(text)

        if not output_path:
            output_path = os.path.join(
                os.path.expanduser("~"),
                f'report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
            )

        pdf = FPDF(orientation='L', unit='mm', format='A4')
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)

        # إضافة الخط العربي
        if os.path.exists(font_path):
            pdf.add_font('Cairo', '', font_path, uni=True)
            pdf.add_font('Cairo', 'B', font_path, uni=True)
            font_name = 'Cairo'
        else:
            font_name = 'Helvetica'

        # الشعار
        if logo_path and os.path.exists(logo_path):
            try:
                pdf.image(logo_path, x=10, y=8, w=20)
            except Exception:
                pass

        # اسم المؤسسة
        pdf.set_font(font_name, size=16)
        pdf.set_text_color(21, 101, 192)
        pdf.cell(0, 10, ar(institution_name), ln=True, align='C')

        # عنوان التقرير
        pdf.set_font(font_name, size=14)
        pdf.cell(0, 8, ar(report_type), ln=True, align='C')

        # تاريخ الإصدار
        pdf.set_font(font_name, size=10)
        pdf.set_text_color(100, 100, 100)
        pdf.cell(0, 6, ar(f"تاريخ الإصدار: {datetime.now().strftime('%Y-%m-%d')}"), ln=True, align='C')
        pdf.ln(5)

        # جدول الصادر
        if data.get('outgoing'):
            pdf.set_font(font_name, size=12)
            pdf.set_text_color(21, 101, 192)
            pdf.cell(0, 8, ar('المراسلات الصادرة'), ln=True, align='R')
            pdf.ln(2)

            headers = ['الحالة', 'المعني', 'الجهة', 'الموضوع', 'التاريخ', 'رقم الصادر']
            col_widths = [25, 35, 35, 80, 30, 30]

            # رأس الجدول
            pdf.set_fill_color(21, 101, 192)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font(font_name, size=9)
            for i, (h, w) in enumerate(zip(headers, col_widths)):
                pdf.cell(w, 8, ar(h), border=1, align='C', fill=True)
            pdf.ln()

            # بيانات الجدول
            pdf.set_text_color(0, 0, 0)
            for idx, row in enumerate(data['outgoing']):
                fill = idx % 2 == 0
                if fill:
                    pdf.set_fill_color(227, 242, 253)
                else:
                    pdf.set_fill_color(255, 255, 255)

                cells = [
                    row.get('status', ''),
                    row.get('handler_name', ''),
                    row.get('entity_name', ''),
                    truncate(row.get('subject', ''), 30),
                    row.get('date', ''),
                    str(row.get('number', '')),
                ]
                for cell, w in zip(cells, col_widths):
                    pdf.cell(w, 7, ar(cell), border=1, align='C', fill=True)
                pdf.ln()
            pdf.ln(5)

        # جدول الوارد
        if data.get('incoming'):
            pdf.set_font(font_name, size=12)
            pdf.set_text_color(46, 125, 50)
            pdf.cell(0, 8, ar('المراسلات الواردة'), ln=True, align='R')
            pdf.ln(2)

            headers2 = ['الحالة', 'المعني', 'الجهة', 'الموضوع', 'تاريخ الاستلام', 'رقم الوارد']
            col_widths2 = [25, 35, 35, 80, 30, 30]

            pdf.set_fill_color(46, 125, 50)
            pdf.set_text_color(255, 255, 255)
            pdf.set_font(font_name, size=9)
            for h, w in zip(headers2, col_widths2):
                pdf.cell(w, 8, ar(h), border=1, align='C', fill=True)
            pdf.ln()

            pdf.set_text_color(0, 0, 0)
            for idx, row in enumerate(data['incoming']):
                fill = idx % 2 == 0
                if fill:
                    pdf.set_fill_color(232, 245, 233)
                else:
                    pdf.set_fill_color(255, 255, 255)

                cells2 = [
                    row.get('status', ''),
                    row.get('handler_name', ''),
                    row.get('entity_name', ''),
                    truncate(row.get('subject', ''), 30),
                    row.get('receive_date', ''),
                    str(row.get('number', '')),
                ]
                for cell, w in zip(cells2, col_widths2):
                    pdf.cell(w, 7, ar(cell), border=1, align='C', fill=True)
                pdf.ln()

        pdf.output(output_path)
        return output_path

    except Exception as e:
        print(f"Error generating PDF: {e}")
        return None


def truncate(text, max_len):
    if not text:
        return ''
    return text[:max_len] + '...' if len(text) > max_len else text
