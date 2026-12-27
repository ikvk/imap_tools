import datetime
from imap_tools import EmailAddress

DATA = dict(
    subject='Stock report',
    from_='orders@example.com',
    to=('warehouse@example.com',),
    cc=(),
    bcc=(),
    reply_to=(),
    date=datetime.datetime(2025, 1, 6, 8, 0, tzinfo=datetime.timezone.utc),
    date_str='Mon, 06 Jan 2025 08:00:00 +0000',
    text='See attached.',
    html='',
    headers={
        'from': ('orders@example.com',),
        'to': ('warehouse@example.com',),
        'date': ('Mon, 06 Jan 2025 08:00:00 +0000',),
        'subject': ('Stock report',),
        'mime-version': ('1.0',),
        'content-type': ('multipart/mixed; boundary="report"',),
    },
    attachments=[
        dict(
            filename='',
            content_id='',
            content_disposition='attachment',
            content_type='text/plain',
            payload=b'SKU-1,12',
        ),
        dict(
            filename='',
            content_id='',
            content_disposition='attachment',
            content_type='text/html',
            payload=b'<p>SKU-1,12</p>',
        ),
    ],
    from_values=EmailAddress(name='', email='orders@example.com'),
    to_values=(EmailAddress(name='', email='warehouse@example.com'),),
    cc_values=(),
    bcc_values=(),
    reply_to_values=(),
)
