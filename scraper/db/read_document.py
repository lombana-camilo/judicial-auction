"""Decrypt a stored remate document, for inspection.

python -m db.read_document <file_uuid>              # print the extracted text
python -m db.read_document <file_uuid> --out a.pdf  # write the original file
python -m db.read_document --list                   # documents, newest first (no decryption)
"""

import argparse
import hashlib
import sys

from db.models.remate_document_model import RemateDocument
from db.postgres import SessionLocal
from helpers.encryption import DocumentCipher, InvalidToken


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("file_uuid", nargs="?")
    parser.add_argument("--out", help="write the decrypted original file here")
    parser.add_argument("--list", action="store_true", help="list stored documents")
    args = parser.parse_args()

    with SessionLocal() as session:
        if args.list:
            for doc in session.query(RemateDocument).order_by(RemateDocument.downloaded_at.desc()):
                sys.stdout.write(
                    f"{doc.file_uuid}  remate {doc.remate_article_id}  {doc.size_bytes:>9} B  "
                    f"text {doc.text_chars}  {doc.name}\n"
                )
            return 0
        if not args.file_uuid:
            parser.error("file_uuid is required unless --list is given")

        document = session.get(RemateDocument, args.file_uuid)
        if document is None:
            sys.stderr.write(f"No document {args.file_uuid}\n")
            return 1

        cipher = DocumentCipher.from_env()
        try:
            content = cipher.decrypt(document.content_encrypted)
        except InvalidToken:
            sys.stderr.write(
                "Cannot decrypt: wrong DOCUMENTS_ENCRYPTION_KEYS, or the data was altered\n"
            )
            return 3
        if hashlib.sha256(content).hexdigest() != document.sha256:
            sys.stderr.write("Checksum mismatch: the stored document does not match its SHA-256\n")
            return 2
        if args.out:
            with open(args.out, "wb") as file:
                file.write(content)
            sys.stdout.write(f"Wrote {len(content)} bytes to {args.out} (checksum verified)\n")
        elif document.text_encrypted is not None:
            sys.stdout.write(cipher.decrypt(document.text_encrypted).decode() + "\n")
        else:
            sys.stdout.write("This document has no text layer; use --out to save the file.\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
