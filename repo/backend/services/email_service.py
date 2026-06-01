import aiosmtplib
from email.message import EmailMessage
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from config import settings
from api.schemas import FocusGroupReport, EmailStatus


class EmailService:
    def __init__(self):
        self.smtp_host = settings.SMTP_HOST
        self.smtp_port = settings.SMTP_PORT
        self.smtp_username = settings.SMTP_USERNAME
        self.smtp_password = settings.SMTP_PASSWORD
        self.from_email = settings.SMTP_FROM_EMAIL
        self.default_recipients = [e.strip() for e in settings.MARKETING_EMAILS if e.strip()]

    def _build_html_content(self, report: FocusGroupReport) -> str:
        now = datetime.now().strftime("%Y年%m月%d日 %H:%M")

        key_insights_html = "".join([
            f"<li style='margin-bottom: 8px;'>{insight}</li>"
            for insight in report.key_insights[:5]
        ])

        recommendations_html = "".join([
            f"<li style='margin-bottom: 8px;'>{rec}</li>"
            for i, rec in enumerate(report.recommendations[:5])
        ])

        html = f"""
        <div style="font-family: 'Microsoft YaHei', Arial, sans-serif; max-width: 800px; margin: 0 auto; padding: 20px;">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 12px 12px 0 0; color: white;">
                <h1 style="margin: 0; font-size: 24px;">虚拟焦点小组报告</h1>
                <p style="margin: 10px 0 0 0; opacity: 0.9;">生成时间: {now}</p>
            </div>

            <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 12px 12px;">
                <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px; border-left: 4px solid #667eea;">
                    <h2 style="margin: 0 0 10px 0; color: #333; font-size: 18px;">讨论主题</h2>
                    <p style="margin: 0; color: #555; font-size: 16px;">{report.topic}</p>
                </div>

                <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                    <h2 style="margin: 0 0 15px 0; color: #333; font-size: 18px;">执行摘要</h2>
                    <p style="margin: 0; color: #555; line-height: 1.8;">{report.executive_summary}</p>
                </div>

                <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                    <h2 style="margin: 0 0 15px 0; color: #333; font-size: 18px;">🔑 关键洞察</h2>
                    <ul style="margin: 0; padding-left: 20px; color: #555; line-height: 1.8;">
                        {key_insights_html}
                    </ul>
                </div>

                <div style="background: white; padding: 20px; border-radius: 8px; margin-bottom: 20px;">
                    <h2 style="margin: 0 0 15px 0; color: #333; font-size: 18px;">💡 行动建议</h2>
                    <ol style="margin: 0; padding-left: 20px; color: #555; line-height: 1.8;">
                        {recommendations_html}
                    </ol>
                </div>

                <div style="background: #e8f4fd; padding: 20px; border-radius: 8px; border-left: 4px solid #3498db;">
                    <p style="margin: 0; color: #2980b9; font-size: 14px;">
                        📎 完整的Markdown报告已作为附件发送，包含详细的参与者画像、完整讨论记录和深度分析。
                    </p>
                </div>
            </div>

            <div style="text-align: center; margin-top: 20px; color: #999; font-size: 12px;">
                <p>本报告由AI自动生成 | 虚拟焦点小组系统</p>
            </div>
        </div>
        """
        return html

    def _build_plain_text(self, report: FocusGroupReport) -> str:
        text = f"""虚拟焦点小组报告
生成时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M')}
讨论主题: {report.topic}

=== 执行摘要 ===
{report.executive_summary}

=== 关键洞察 ===
"""
        for i, insight in enumerate(report.key_insights, 1):
            text += f"{i}. {insight}\n"

        text += "\n=== 行动建议 ===\n"
        for i, rec in enumerate(report.recommendations, 1):
            text += f"{i}. {rec}\n"

        text += "\n完整报告请查看附件。\n"
        return text

    async def send_report(
        self,
        report: FocusGroupReport,
        report_file: Path,
        custom_recipients: Optional[List[str]] = None
    ) -> EmailStatus:
        recipients = custom_recipients or self.default_recipients

        if not recipients:
            return EmailStatus(
                sent=False,
                recipients=[],
                error="没有配置收件人邮箱"
            )

        if not self.smtp_username or not self.smtp_password:
            return EmailStatus(
                sent=False,
                recipients=recipients,
                error="SMTP配置不完整"
            )

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"[焦点小组报告] {report.topic}"
            msg["From"] = self.from_email
            msg["To"] = ", ".join(recipients)

            html_content = self._build_html_content(report)
            plain_content = self._build_plain_text(report)

            msg.attach(MIMEText(plain_content, "plain", "utf-8"))
            msg.attach(MIMEText(html_content, "html", "utf-8"))

            with open(report_file, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())

            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename=focus_group_report_{report.session_id[:8]}.md"
            )
            msg.attach(part)

            await aiosmtplib.send(
                msg,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_username,
                password=self.smtp_password,
                start_tls=True
            )

            return EmailStatus(
                sent=True,
                recipients=recipients,
                error=None
            )

        except Exception as e:
            return EmailStatus(
                sent=False,
                recipients=recipients,
                error=str(e)
            )

    async def send_status_notification(
        self,
        session_id: str,
        topic: str,
        status: str,
        error: Optional[str] = None
    ) -> EmailStatus:
        recipients = self.default_recipients

        if not recipients:
            return EmailStatus(sent=False, recipients=[], error="No recipients configured")

        try:
            msg = EmailMessage()
            msg["Subject"] = f"[系统通知] 焦点小组任务{status}"
            msg["From"] = self.from_email
            msg["To"] = ", ".join(recipients)

            body = f"""
会话ID: {session_id}
讨论主题: {topic}
状态: {status}
时间: {datetime.now().strftime('%Y年%m月%d日 %H:%M:%S')}
"""
            if error:
                body += f"\n错误信息: {error}\n"

            msg.set_content(body)

            await aiosmtplib.send(
                msg,
                hostname=self.smtp_host,
                port=self.smtp_port,
                username=self.smtp_username,
                password=self.smtp_password,
                start_tls=True
            )

            return EmailStatus(sent=True, recipients=recipients, error=None)
        except Exception as e:
            return EmailStatus(sent=False, recipients=recipients, error=str(e))
