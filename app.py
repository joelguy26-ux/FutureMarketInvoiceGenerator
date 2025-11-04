#!/usr/bin/env python3
"""
Future Market Invoice Generator
Flask Web Application for Professional PDF Invoice Generation
"""

from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from datetime import datetime, timedelta
import os
import uuid

try:
    from PIL import Image as PILImage
    from collections import Counter
except ImportError:
    PILImage = None
    Counter = None

try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib import colors
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
except ImportError:
    print("Error: reportlab is not installed. Please run: pip install reportlab")
    import sys
    sys.exit(1)

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'

# Remove session usage if not needed
# app.config['SESSION_TYPE'] = 'filesystem'

# Default business info (can be customized)
DEFAULT_BUSINESS_INFO = {
    'name': 'Your Business Name',
    'address': '123 Your Street, City, State, ZIP',
    'phone': '(555) 123-4567',
    'email': 'hello@yourbusiness.com',
    'website': 'www.yourbusiness.com',
    'payment_info': 'Bank: Your Bank Name | Account: 123456789 | Routing: 987654321'
}


def extract_dominant_color(image_path):
    """
    Extract the dominant color from an image.
    Returns hex color code or None if extraction fails.
    """
    if not PILImage or not image_path or not os.path.exists(image_path):
        return None
    
    try:
        # Open and resize image for faster processing
        img = PILImage.open(image_path)
        
        # Convert RGBA to RGB if needed
        if img.mode == 'RGBA':
            # Create white background
            background = PILImage.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[3])  # Use alpha channel as mask
            img = background
        elif img.mode != 'RGB':
            img = img.convert('RGB')
        
        # Resize to speed up processing (max 200x200)
        img.thumbnail((200, 200), PILImage.Resampling.LANCZOS)
        
        # Get all pixels
        pixels = list(img.getdata())
        
        # Remove white/very light colors (background) - threshold at RGB > 240
        filtered_pixels = [p for p in pixels if not all(c > 240 for c in p)]
        
        if not filtered_pixels:
            # If all pixels are white/light, use original pixels
            filtered_pixels = pixels
        
        # Get most common color (simple approach)
        # Round colors to reduce noise (group similar colors)
        rounded_pixels = [tuple(c // 10 * 10 for c in p) for p in filtered_pixels]
        color_counts = Counter(rounded_pixels)
        
        # Get the most common color
        dominant_rgb = color_counts.most_common(1)[0][0]
        
        # Convert to hex
        hex_color = f"#{dominant_rgb[0]:02x}{dominant_rgb[1]:02x}{dominant_rgb[2]:02x}"
        
        return hex_color
        
    except Exception as e:
        print(f"Warning: Could not extract color from logo: {e}")
        return None


def is_color_light(hex_color):
    """
    Determine if a color is light (returns True) or dark (returns False).
    Uses relative luminance formula.
    """
    if not hex_color or hex_color[0] != '#':
        return False
    
    try:
        # Convert hex to RGB
        r = int(hex_color[1:3], 16)
        g = int(hex_color[3:5], 16)
        b = int(hex_color[5:7], 16)
        
        # Calculate relative luminance
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        
        # If luminance > 0.5, color is light
        return luminance > 0.5
    except:
        return False


class InvoiceGenerator:
    """PDF Invoice Generator Class"""
    
    def __init__(self, business_info):
        self.business_info = business_info
        self.invoice_number = self._generate_invoice_number()
        self.issue_date = datetime.now().strftime("%B %d, %Y")
        self.styles = getSampleStyleSheet()
        
    def _generate_invoice_number(self):
        """Generate unique invoice number"""
        timestamp = datetime.now().strftime("%Y%m%d")
        unique_id = str(uuid.uuid4())[:8].upper()
        return f"INV-{timestamp}-{unique_id}"
    
    def _parse_due_date(self, due_date_str):
        """Parse due date - supports dd/mm/yyyy format or other formats"""
        # Check if it's in dd/mm/yyyy format
        if '/' in due_date_str and len(due_date_str.split('/')) == 3:
            try:
                parts = due_date_str.split('/')
                day, month, year = int(parts[0]), int(parts[1]), int(parts[2])
                date_obj = datetime(year, month, day)
                return date_obj.strftime("%B %d, %Y")
            except:
                return due_date_str
        # Legacy support for "X days from issue"
        elif "days from issue" in due_date_str.lower():
            try:
                days = int(due_date_str.split()[0])
                due_date = datetime.now() + timedelta(days=days)
                return due_date.strftime("%B %d, %Y")
            except ValueError:
                return due_date_str
        # If already formatted, return as is
        return due_date_str
    
    def generate_pdf(self, invoice_data, output_filename, logo_path=None, logo_color=None):
        """Generate clean, minimal PDF invoice"""
        doc = SimpleDocTemplate(
            output_filename,
            pagesize=letter,
            rightMargin=0.75*inch,
            leftMargin=0.75*inch,
            topMargin=0.75*inch,
            bottomMargin=0.75*inch
        )
        
        story = []
        
        # Determine color to use - use extracted logo color or default
        accent_color = logo_color if logo_color else '#1e293b'
        accent_color_obj = colors.HexColor(accent_color)
        
        # Determine text color for table headers based on background brightness
        header_text_color = colors.white if not is_color_light(accent_color) else colors.HexColor('#1e293b')
        
        # Clean, minimal styles
        business_name_style = ParagraphStyle(
            'BusinessName',
            parent=self.styles['Normal'],
            fontSize=18,
            textColor=accent_color_obj,
            spaceAfter=6,
            alignment=TA_LEFT,
            fontName='Helvetica-Bold'
        )
        
        normal_style = ParagraphStyle(
            'CleanNormal',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#475569'),
            spaceAfter=4,
            leading=12
        )
        
        # Header section: Logo (right) and Business Name (left)
        business_name_text = Paragraph(f"<b>{self.business_info['name']}</b>", business_name_style)
        
        # Handle logo - if provided, place it on the right
        logo_element = ''
        if logo_path and os.path.exists(logo_path):
            try:
                logo_element = Image(logo_path, width=1.5*inch, height=0.75*inch)
            except Exception as e:
                print(f"Warning: Could not load logo: {e}")
                logo_element = ''
        
        # Create header table: Business name (left), Logo (right)
        header_table = Table([[business_name_text, logo_element]], colWidths=[4.5*inch, 2*inch])
        header_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'LEFT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TOPPADDING', (0, 0), (-1, -1), 0),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
        ]))
        
        story.append(header_table)
        story.append(Spacer(1, 0.15*inch))
        
        # Business contact info (minimal, left-aligned)
        contact_lines = []
        if self.business_info.get('address'):
            contact_lines.append(self.business_info['address'])
        if self.business_info.get('phone') or self.business_info.get('email'):
            contact_parts = []
            if self.business_info.get('phone'):
                contact_parts.append(self.business_info['phone'])
            if self.business_info.get('email'):
                contact_parts.append(self.business_info['email'])
            contact_lines.append(' | '.join(contact_parts))
        if self.business_info.get('website'):
            contact_lines.append(self.business_info['website'])
        
        if contact_lines:
            contact_text = '<br/>'.join(contact_lines)
            story.append(Paragraph(contact_text, normal_style))
            story.append(Spacer(1, 0.3*inch))
        
        # Invoice title and details (clean layout)
        invoice_title = Paragraph("INVOICE", ParagraphStyle(
            'InvoiceTitle',
            parent=self.styles['Heading1'],
            fontSize=20,
            textColor=accent_color_obj,
            spaceAfter=15,
            alignment=TA_LEFT,
            fontName='Helvetica-Bold'
        ))
        story.append(invoice_title)
        
        # Invoice details - simple list style
        details_style = ParagraphStyle(
            'Details',
            parent=self.styles['Normal'],
            fontSize=9,
            textColor=colors.HexColor('#475569'),
            spaceAfter=3
        )
        
        story.append(Paragraph(f"Invoice Number: <b>{self.invoice_number}</b>", details_style))
        story.append(Paragraph(f"Issue Date: {self.issue_date}", details_style))
        story.append(Paragraph(f"Due Date: {self._parse_due_date(invoice_data['due_date'])}", details_style))
        story.append(Spacer(1, 0.25*inch))
        
        # Bill To - clean section
        bill_to_title = Paragraph("Bill To", ParagraphStyle(
            'SectionTitle',
            parent=self.styles['Normal'],
            fontSize=11,
            textColor=accent_color_obj,
            spaceAfter=6,
            fontName='Helvetica-Bold'
        ))
        story.append(bill_to_title)
        
        client_info_lines = [f"<b>{invoice_data['client_name']}</b>"]
        if invoice_data.get('client_email'):
            client_info_lines.append(invoice_data['client_email'])
        if invoice_data.get('client_address'):
            client_info_lines.append(invoice_data['client_address'])
        
        client_text = '<br/>'.join(client_info_lines)
        story.append(Paragraph(client_text, normal_style))
        story.append(Spacer(1, 0.3*inch))
        
        # Items table - minimal design
        line_total = float(invoice_data['quantity']) * float(invoice_data['rate'])
        tax_amount = line_total * (float(invoice_data['tax_percent']) / 100)
        subtotal = line_total
        total = subtotal + tax_amount
        
        items_data = [
            ['Description', 'Hours', 'Hourly Rate', 'Amount']
        ]
        
        items_data.append([
            invoice_data['service_name'],
            f"{float(invoice_data['quantity']):.1f}",
            f"${float(invoice_data['rate']):.2f}",
            f"${line_total:.2f}"
        ])
        
        items_table = Table(items_data, colWidths=[3.5*inch, 0.8*inch, 1*inch, 1*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), accent_color_obj),
            ('TEXTCOLOR', (0, 0), (-1, 0), header_text_color),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 0), (-1, 0), 8),
            ('TOPPADDING', (0, 1), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
            ('LINEBELOW', (0, 0), (-1, 0), 1, accent_color_obj),
        ]))
        
        story.append(items_table)
        story.append(Spacer(1, 0.25*inch))
        
        # Totals - clean, right-aligned
        totals_data = [
            ['Subtotal', f"${subtotal:.2f}"],
            [f"Tax ({invoice_data['tax_percent']})", f"${tax_amount:.2f}"],
        ]
        
        totals_table = Table(totals_data, colWidths=[4*inch, 2*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('TOPPADDING', (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ]))
        
        story.append(totals_table)
        
        # Total due - highlighted
        total_style = TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
            ('ALIGN', (1, 0), (1, 0), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('TEXTCOLOR', (0, 0), (-1, -1), accent_color_obj),
            ('TOPPADDING', (0, 0), (-1, -1), 8),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
            ('LINEABOVE', (0, 0), (-1, 0), 1.5, accent_color_obj),
        ])
        
        total_table = Table([['Total Due', f"${total:.2f}"]], colWidths=[4*inch, 2*inch])
        total_table.setStyle(total_style)
        story.append(total_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Notes and payment info (if provided) - minimal
        if invoice_data.get('notes'):
            notes_title = Paragraph("Notes", ParagraphStyle(
                'NotesTitle',
                parent=self.styles['Normal'],
                fontSize=10,
                textColor=accent_color_obj,
                spaceAfter=4,
                fontName='Helvetica-Bold'
            ))
            story.append(notes_title)
            story.append(Paragraph(invoice_data['notes'], normal_style))
            story.append(Spacer(1, 0.2*inch))
        
        if self.business_info.get('payment_info'):
            payment_title = Paragraph("Payment Information", ParagraphStyle(
                'PaymentTitle',
                parent=self.styles['Normal'],
                fontSize=10,
                textColor=accent_color_obj,
                spaceAfter=4,
                fontName='Helvetica-Bold'
            ))
            story.append(payment_title)
            story.append(Paragraph(self.business_info['payment_info'], normal_style))
        
        doc.build(story)
        print(f"✓ Invoice successfully generated: {output_filename}")


@app.route('/')
def landing():
    """Landing page with benefits and CTA"""
    return render_template('landing.html')


@app.route('/create')
def index():
    """Main page with invoice form"""
    return render_template('index.html', business_info=DEFAULT_BUSINESS_INFO)


@app.route('/generate', methods=['POST'])
def generate_invoice():
    """Generate PDF invoice from form data"""
    logo_path = None
    
    try:
        # Get form data
        business_info = {
            'name': request.form.get('business_name', DEFAULT_BUSINESS_INFO['name']),
            'address': request.form.get('business_address', DEFAULT_BUSINESS_INFO['address']),
            'phone': request.form.get('business_phone', DEFAULT_BUSINESS_INFO['phone']),
            'email': request.form.get('business_email', DEFAULT_BUSINESS_INFO['email']),
            'website': request.form.get('business_website', DEFAULT_BUSINESS_INFO['website']),
            'payment_info': request.form.get('payment_info', DEFAULT_BUSINESS_INFO['payment_info'])
        }
        
        # Handle due date - convert from YYYY-MM-DD to formatted date
        due_date_raw = request.form.get('due_date', '')
        if due_date_raw:
            try:
                # Parse YYYY-MM-DD format from date input
                date_obj = datetime.strptime(due_date_raw, '%Y-%m-%d')
                due_date = date_obj.strftime('%d/%m/%Y')
            except:
                due_date = due_date_raw
        else:
            # Default to 30 days from now
            future_date = datetime.now() + timedelta(days=30)
            due_date = future_date.strftime('%d/%m/%Y')
        
        invoice_data = {
            'client_name': request.form.get('client_name', ''),
            'client_email': request.form.get('client_email', ''),
            'client_address': request.form.get('client_address', ''),
            'service_name': request.form.get('service_name', ''),
            'quantity': float(request.form.get('quantity', 0)),
            'rate': float(request.form.get('rate', 0)),
            'tax_percent': float(request.form.get('tax_percent', 0)),
            'due_date': due_date,
            'notes': request.form.get('notes', '')
        }
        
        # Validate required fields
        if not invoice_data['client_name'] or not invoice_data['service_name']:
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('index'))
        
        # Handle logo upload and extract color
        logo_path = None
        logo_color = None
        
        if 'logo' in request.files:
            logo_file = request.files['logo']
            if logo_file and logo_file.filename:
                # Create uploads directory
                upload_dir = os.path.join('static', 'uploads')
                os.makedirs(upload_dir, exist_ok=True)
                
                # Save uploaded logo
                filename = f"logo_{datetime.now().strftime('%Y%m%d%H%M%S')}_{logo_file.filename}"
                logo_path = os.path.join(upload_dir, filename)
                logo_file.save(logo_path)
                
                # Validate file size (max 2MB)
                if os.path.getsize(logo_path) > 2 * 1024 * 1024:
                    os.remove(logo_path)
                    flash('Logo file is too large. Maximum size is 2MB.', 'error')
                    return redirect(url_for('index'))
                
                # Extract dominant color from logo
                logo_color = extract_dominant_color(logo_path)
        
        # Generate invoice
        generator = InvoiceGenerator(business_info)
        
        # Create temporary file in memory
        output_filename = f"Invoice_{invoice_data['client_name'].replace(' ', '_')}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        temp_path = os.path.join('static', 'temp', output_filename)
        
        # Create temp directory if it doesn't exist
        os.makedirs(os.path.join('static', 'temp'), exist_ok=True)
        
        # Generate PDF with logo and extracted color if provided
        generator.generate_pdf(invoice_data, temp_path, logo_path=logo_path, logo_color=logo_color)
        
        # Clean up uploaded logo after use
        if logo_path and os.path.exists(logo_path):
            try:
                os.remove(logo_path)
            except:
                pass  # Ignore cleanup errors
        
        # Return PDF file for download
        return send_file(temp_path, as_attachment=True, download_name=output_filename)
        
    except Exception as e:
        flash(f'Error generating invoice: {str(e)}', 'error')
        return redirect(url_for('index'))


@app.route('/preview', methods=['POST'])
def preview_invoice():
    """Preview invoice calculations (AJAX endpoint)"""
    try:
        quantity = float(request.form.get('quantity', 0))
        rate = float(request.form.get('rate', 0))
        tax_percent = float(request.form.get('tax_percent', 0))
        
        subtotal = quantity * rate
        tax_amount = subtotal * (tax_percent / 100)
        total = subtotal + tax_amount
        
        return {
            'subtotal': f"${subtotal:.2f}",
            'tax_amount': f"${tax_amount:.2f}",
            'tax_percent': f"{tax_percent}%",
            'total': f"${total:.2f}"
        }
    except Exception as e:
        return {'error': str(e)}


if __name__ == '__main__':
    # Create necessary directories
    os.makedirs(os.path.join('static', 'temp'), exist_ok=True)
    os.makedirs('templates', exist_ok=True)
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)

