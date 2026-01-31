from copy import deepcopy

from rest_framework.response import Response

from apps.common.dataclass import ErrorResponse, SuccessResponse


def inject_data_to_code_object(code_object: SuccessResponse | ErrorResponse | dict, data) -> dict:
    if not data:
        return code_object

    code_object = deepcopy(code_object)

    if isinstance(data, dict) and "message" in data:
        code_object["message"] = data.pop("message")

    if not isinstance(code_object, dict):
        code_object = code_object.model_dump()

        code_object["data"] = data
    else:
        code_object["data"] = data

    return code_object


def response_formatter(code_object: SuccessResponse | ErrorResponse | dict, data=None) -> Response:
    if not isinstance(code_object, dict):
        code_object = code_object.model_dump()

    code_object = inject_data_to_code_object(code_object, data)
    return Response(code_object, code_object["status"])
