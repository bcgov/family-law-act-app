

import json
import logging
from django.http import Http404, HttpResponse

from api.efiling import EFilingRejection
from api.models import EFilingSubmission
from rest_framework import permissions
from rest_framework import generics


logger = logging.getLogger(__name__)


class EFilingDocumentView(generics.GenericAPIView):
    permission_classes = (permissions.IsAuthenticated,)


    def __init__(self):
        self.efiling_rejection = EFilingRejection()
    


    def get(self, request, package_id, doc_id):
        if not EFilingSubmission.objects.filter(
            package_number=str(package_id), application__user_id=request.user.id
        ).exists():
            raise Http404
        self.efiling_rejection.generate_header(request)
        package_documents = self.efiling_rejection.get_rejected_info(package_id)            
        if not package_documents:
            return HttpResponse(status=503)
        try:
            documents = json.loads(package_documents).get("documents", [])
            if not isinstance(documents, list):
                raise ValueError("Invalid package documents")
        except (ValueError, TypeError, AttributeError) as exc:
            logger.warning("Unable to validate e-filing package documents: %s", type(exc).__name__)
            return HttpResponse(status=503)
        if not any(isinstance(doc, dict) and str(doc.get("identifier")) == str(doc_id) for doc in documents):
            raise Http404
        pdf_content = self.efiling_rejection.get_efiling_document(package_id, doc_id)
        if not pdf_content:
            return HttpResponse(status=503)

        response = HttpResponse(content_type="application/pdf")
        response["Content-Disposition"] = 'attachment; filename="Doc.pdf"'
        response.write(pdf_content)

        return response


        
        
        
