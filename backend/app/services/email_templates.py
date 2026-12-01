import html

APP_NAME = "SmartTask"
APP_URL = "https://app.smart-task.my.id"
BRAND_PRIMARY = "#4f46e5"
BRAND_DARK = "#1e1b4b"
TEXT_MAIN = "#0f172a"
TEXT_MUTED = "#64748b"
BG_PAGE = "#f1f5f9"
BG_CARD = "#ffffff"
BORDER_SUBTLE = "#e2e8f0"


def _render_shell(preheader: str, badge_text: str, badge_bg: str, badge_color: str, heading: str, body_html: str) -> str:
    safe_preheader = html.escape(preheader)
    safe_badge = html.escape(badge_text)
    safe_heading = html.escape(heading)
    safe_app_url = html.escape(APP_URL)

    return f"""<!DOCTYPE html>
<html lang="id">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{safe_heading}</title>
</head>
<body style="margin:0;padding:0;background-color:{BG_PAGE};font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:{TEXT_MAIN};">
  <span style="display:none;font-size:1px;color:{BG_PAGE};line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;">
    {safe_preheader}
  </span>

  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:{BG_PAGE};padding:32px 14px;">
    <tr>
      <td align="center">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="max-width:560px;background-color:{BG_CARD};border-radius:16px;overflow:hidden;border:1px solid {BORDER_SUBTLE};box-shadow:0 10px 25px -5px rgba(15,23,42,0.06);">
          <!-- Top Brand Bar -->
          <tr>
            <td style="background:linear-gradient(135deg,{BRAND_PRIMARY} 0%,{BRAND_DARK} 100%);padding:20px 28px;">
              <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
                <tr>
                  <td align="left" style="color:#ffffff;font-size:18px;font-weight:700;letter-spacing:-0.2px;">
                    &#10003;&nbsp;{APP_NAME}
                  </td>
                  <td align="right">
                    <span style="display:inline-block;background-color:{badge_bg};color:{badge_color};font-size:11px;font-weight:700;padding:4px 10px;border-radius:999px;letter-spacing:0.4px;text-transform:uppercase;">
                      {safe_badge}
                    </span>
                  </td>
                </tr>
              </table>
            </td>
          </tr>

          <!-- Main Content -->
          <tr>
            <td style="padding:28px;">
              <h1 style="margin:0 0 10px 0;font-size:22px;line-height:1.3;font-weight:700;color:{TEXT_MAIN};letter-spacing:-0.3px;">
                {safe_heading}
              </h1>
              {body_html}
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="background-color:#f8fafc;padding:18px 28px;border-top:1px solid {BORDER_SUBTLE};text-align:center;">
              <p style="margin:0 0 4px 0;font-size:12px;color:{TEXT_MUTED};">
                Pesan otomatis dari <strong style="color:{TEXT_MAIN};">{APP_NAME}</strong>
              </p>
              <p style="margin:0;font-size:12px;color:{TEXT_MUTED};">
                <a href="{safe_app_url}" style="color:{BRAND_PRIMARY};text-decoration:none;font-weight:600;">{safe_app_url}</a>
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>"""


def build_otp_email(otp_code: str, expires_minutes: int = 15) -> tuple[str, str]:
    safe_code = html.escape(str(otp_code).strip())
    spaced_code = " ".join(list(safe_code)) if len(safe_code) <= 8 else safe_code

    body_html = f"""
      <p style="margin:0 0 20px 0;font-size:15px;line-height:1.6;color:{TEXT_MUTED};">
        Gunakan kode verifikasi satu kali di bawah ini untuk mengonfirmasi email dan melanjutkan akses akun {APP_NAME} kamu:
      </p>

      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 20px 0;">
        <tr>
          <td align="center" style="background-color:#eef2ff;border:1.5px dashed #a5b4fc;border-radius:12px;padding:22px 16px;">
            <div style="font-size:11px;font-weight:700;text-transform:uppercase;letter-spacing:1.1px;color:{BRAND_PRIMARY};margin-bottom:8px;">
              Kode Verifikasi OTP
            </div>
            <div style="font-size:32px;font-weight:800;letter-spacing:8px;color:{BRAND_DARK};font-family:'Courier New',Courier,monospace;">
              {spaced_code}
            </div>
          </td>
        </tr>
      </table>

      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#fffbeb;border-left:4px solid #f59e0b;border-radius:8px;margin-bottom:8px;">
        <tr>
          <td style="padding:12px 14px;font-size:13px;line-height:1.55;color:#78350f;">
            Kode berlaku selama <strong>{expires_minutes} menit</strong>. Demi keamanan akun, jangan bagikan kode ini kepada siapa pun—termasuk pihak yang mengatasnamakan {APP_NAME}.
          </td>
        </tr>
      </table>
    """

    html_body = _render_shell(
        preheader=f"Kode OTP {APP_NAME} kamu: {safe_code} (berlaku {expires_minutes} menit)",
        badge_text="Keamanan Akun",
        badge_bg="rgba(255,255,255,0.18)",
        badge_color="#ffffff",
        heading="Verifikasi Alamat Email Kamu",
        body_html=body_html,
    )

    text_body = (
        f"SmartTask — Kode Verifikasi OTP\n"
        f"================================\n\n"
        f"Kode OTP kamu: {safe_code}\n"
        f"Berlaku selama: {expires_minutes} menit\n\n"
        f"Jangan bagikan kode ini kepada siapa pun.\n"
        f"Akses aplikasi: {APP_URL}\n"
    )

    return html_body, text_body


def build_deadline_reminder_email(
    task_title: str,
    course_name: str,
    deadline_str: str,
) -> tuple[str, str]:
    safe_title = html.escape(task_title or "Tugas Kuliah")
    safe_course = html.escape(course_name or "Umum")
    safe_deadline = html.escape(deadline_str or "-")
    safe_app_url = html.escape(APP_URL)

    body_html = f"""
      <p style="margin:0 0 20px 0;font-size:15px;line-height:1.6;color:{TEXT_MUTED};">
        Satu tugasmu sudah mendekati tenggat waktu. Yuk, selesaikan sebelum batas waktunya terlewat:
      </p>

      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="background-color:#f8fafc;border:1px solid {BORDER_SUBTLE};border-left:4px solid #ef4444;border-radius:12px;margin-bottom:24px;">
        <tr>
          <td style="padding:18px 20px;">
            <div style="font-size:17px;font-weight:700;color:{TEXT_MAIN};line-height:1.4;margin-bottom:12px;">
              {safe_title}
            </div>
            <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="font-size:14px;line-height:1.6;">
              <tr>
                <td style="color:{TEXT_MUTED};padding:2px 0;width:110px;">Mata Kuliah</td>
                <td style="color:{TEXT_MAIN};font-weight:600;padding:2px 0;">: {safe_course}</td>
              </tr>
              <tr>
                <td style="color:{TEXT_MUTED};padding:2px 0;width:110px;">Deadline</td>
                <td style="color:#dc2626;font-weight:700;padding:2px 0;">: {safe_deadline}</td>
              </tr>
            </table>
          </td>
        </tr>
      </table>

      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0">
        <tr>
          <td align="center">
            <a href="{safe_app_url}" style="display:inline-block;background-color:{BRAND_PRIMARY};color:#ffffff;font-size:14px;font-weight:600;text-decoration:none;padding:12px 26px;border-radius:10px;">
              Buka SmartTask &rarr;
            </a>
          </td>
        </tr>
      </table>
    """

    html_body = _render_shell(
        preheader=f"Pengingat deadline tugas '{safe_title}' ({safe_deadline})",
        badge_text="Pengingat Deadline",
        badge_bg="#fef2f2",
        badge_color="#b91c1c",
        heading="Tugas Mendekati Deadline",
        body_html=body_html,
    )

    text_body = (
        f"SmartTask — Pengingat Tugas Mendekati Deadline\n"
        f"============================================\n\n"
        f"Tugas       : {safe_title}\n"
        f"Mata Kuliah : {safe_course}\n"
        f"Deadline    : {safe_deadline}\n\n"
        f"Buka aplikasi: {APP_URL}\n"
    )

    return html_body, text_body
