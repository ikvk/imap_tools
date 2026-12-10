import imaplib
import unittest
from unittest.mock import MagicMock, patch

from imap_tools.consts import PYTHON_VERSION_MINOR
from tests.utils import MailboxTestCase, TEST_MAILBOX_NAME_SET, get_test_mailbox
from imap_tools.errors import MailboxFolderSelectError
from imap_tools.folder import FolderInfo
from imap_tools.mailbox import MailBox


class FoldersTest(MailboxTestCase):
    @classmethod
    def setUpClass(cls):
        # delete temp new folders
        for test_mailbox_name in TEST_MAILBOX_NAME_SET:
            mailbox = get_test_mailbox(test_mailbox_name)
            for del_folder in (mailbox.folder_test_new, mailbox.folder_test_new1):
                if mailbox.folder.exists(del_folder):
                    mailbox.folder.delete(del_folder)

    def test_folders(self):
        for mailbox_name, mailbox in self.mailbox_set.items():
            # LIST
            folder_list = mailbox.folder.list(mailbox.folder_test)
            check_folder_set = {mailbox.folder_test_base, mailbox.folder_test_temp1, mailbox.folder_test_temp2}
            self.assertTrue(check_folder_set.issubset(set([i.name for i in folder_list])))
            for folder in folder_list:
                self.assertIs(type(folder.name), str)
                self.assertIs(type(folder.delim), str)
                for flag in folder.flags:
                    self.assertIs(type(flag), str)

            # folder unselected
            if PYTHON_VERSION_MINOR > 8:
                mailbox.folder.unset()
                with self.assertRaises(ValueError):
                    mailbox.folder.status()

            # SET, GET
            mailbox.folder.set(mailbox.folder_test_base)
            self.assertEqual(mailbox.folder.get(), mailbox.folder_test_base)

            # CREATE
            mailbox.folder.create(mailbox.folder_test_new)
            folder_list_names = [i.name for i in mailbox.folder.list(mailbox.folder_test)]
            self.assertTrue(mailbox.folder_test_new in folder_list_names)

            # EXISTS
            self.assertTrue(mailbox.folder.exists(mailbox.folder_test_new))

            # RENAME
            mailbox.folder.rename(mailbox.folder_test_new, mailbox.folder_test_new1)
            folder_list_names = [i.name for i in mailbox.folder.list(mailbox.folder_test)]
            self.assertTrue(mailbox.folder_test_new1 in folder_list_names)
            self.assertFalse(mailbox.folder_test_new in folder_list_names)

            # DELETE
            mailbox.folder.delete(mailbox.folder_test_new1)
            folder_list_names = [i.name for i in mailbox.folder.list(mailbox.folder_test)]
            self.assertFalse(mailbox.folder_test_new1 in folder_list_names)

            # STATUS
            for status_key, status_val in mailbox.folder.status(mailbox.folder_test_base).items():
                self.assertIs(type(status_key), str)
                self.assertIs(type(status_val), int)

            # SUBSCRIBE
            if mailbox.mailbox_name not in ('MAIL_RU', 'YAHOO'):
                mailbox.folder.subscribe(mailbox.folder_test_temp2, False)
                self.assertIn(mailbox.folder_test_temp2, [i.name for i in mailbox.folder.list()])
                self.assertNotIn(mailbox.folder_test_temp2,
                                 [i.name for i in mailbox.folder.list(subscribed_only=1)])
                mailbox.folder.subscribe(mailbox.folder_test_temp2, True)
                self.assertIn(mailbox.folder_test_temp2,
                              [i.name for i in mailbox.folder.list(subscribed_only=1)])

            # error
            if mailbox.mailbox_name not in ('YAHOO',):
                # YAHOO:
                #   imaplib.IMAP4.error: SELECT command error: BAD [b'[TRYCREATE] SELECT error -
                #   Folder does not exist or server encountered an error']
                with self.assertRaises(MailboxFolderSelectError):
                    mailbox.folder.set('__nonexistent_folder__')


class FolderListParseTest(unittest.TestCase):
    """Quoted folder names from LIST must be unquoted per RFC 3501"""

    def _list(self, data):
        client = MagicMock(spec=imaplib.IMAP4)
        client._simple_command.return_value = ('OK', [b'Success'])
        client._untagged_response.return_value = ('OK', data)
        with patch.object(MailBox, '_get_mailbox_client', return_value=client):
            return MailBox('localhost').folder.list()

    def test_quoted_names_with_escapes(self):
        self.assertEqual(
            self._list([
                b'(\\HasNoChildren) "." "a\\\\b"',
                b'(\\HasNoChildren) "." "q\\"\\\\"',
                b'(\\HasNoChildren) "." "c\\\\\\"d"',
                b'(\\HasNoChildren) "\\\\" "x"',
                b'(\\HasNoChildren) "/" INBOX',
            ]),
            [
                FolderInfo(name='a\\b', delim='.', flags=('\\HasNoChildren',)),
                FolderInfo(name='q"\\', delim='.', flags=('\\HasNoChildren',)),
                FolderInfo(name='c\\"d', delim='.', flags=('\\HasNoChildren',)),
                FolderInfo(name='x', delim='\\', flags=('\\HasNoChildren',)),
                FolderInfo(name='INBOX', delim='/', flags=('\\HasNoChildren',)),
            ]
        )

    def test_literal_name_is_not_unescaped(self):
        self.assertEqual(
            self._list([(b'(\\HasNoChildren) "." {4}', b'a\\"b')]),
            [FolderInfo(name='a\\"b', delim='.', flags=('\\HasNoChildren',))]
        )


if __name__ == "__main__":
    unittest.main()
