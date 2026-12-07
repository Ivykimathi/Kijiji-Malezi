from rest_framework import status
from rest_framework.exceptions import APIException


class ContentNotReadyToPublish(APIException):
    status_code = status.HTTP_400_BAD_REQUEST
    default_detail = "Content is missing a source or review details."
    default_code = "content_not_ready"
