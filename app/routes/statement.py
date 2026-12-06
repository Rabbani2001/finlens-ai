from fastapi import APIRouter,UploadFile,File,HTTPException
from app.services.pdf_service import extract_pdf_content
from app.parsers.parser_factory import ParserFactory
from app.services.validation_service import validate_statement


router = APIRouter(prefix="/api/v1/statements",tags=["Bank Statements"])

MAX_FILE_SIZE = 10 * 1024 * 1024


@router.post("/upload")
async def upload_statement(file: UploadFile = File(...)):

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are supported"
        )

    content = await file.read(MAX_FILE_SIZE + 1)

    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=413,
            detail="File exceeds 10 MB limit"
        )

    if not content.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=400,
            detail="Invalid PDF file"
        )

    try:

        # Step 1: Extract PDF content
        pages = extract_pdf_content(content)

        # Step 2: Identify statement format
        parser = ParserFactory.get_parser(pages)

        # Step 3: Parse transactions
        transactions = parser.parse(pages)

        # Step 4: Extract statement metadata
        metadata = parser.extract_metadata(pages)

        # Step 5: Validate financial calculations
        validation = validate_statement(
            transactions,
            **metadata
        )

    except Exception:

        raise HTTPException(
            status_code=422,
            detail="Unable to parse statement format"
        )

    if not validation["is_valid"]:

        raise HTTPException(
            status_code=422,
            detail=validation
        )

    return {
        "status": "success",
        "bank": "DEMO BANK",
        "total_pages": len(pages),
        "summary": validation,
        "transactions": [
            txn.model_dump(mode="json")
            for txn in transactions
        ]
    }
