from django.shortcuts import render
from django.views.decorators.http import require_GET, require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from .representations import serialize_activity, serialize_activities, serialize_activity_by_id,serialize_enrollment,serialize_enrollments
from django.db.models import Count
from django.db.utils import IntegrityError
from django.core.exceptions import ValidationError

from .models import Activity,Participant,Enrollment
from datetime import datetime
from uuid import UUID
from ninja import NinjaAPI, Schema
from pydantic import Field


api = NinjaAPI(title="Activities API", version="1.0.0")
class ActivityOut(Schema):
 id: UUID = Field(description="Identificador único de la actividad.")
 title: str = Field(description="Nombre visible de la actividad.")
 starts_at: datetime = Field(description="Fecha en ISO 8601.",examples=["2026-03-23T18:00:00-03:00"])
 capacity: int = Field(
 ge=0,
 description="Cantidad máxima de participantes.",
 examples=[30],
 )

def response_error(status, code, message):
    return JsonResponse({"error": message, "code": code}, status=status)

@require_GET
def activity_list(request):
    activities = Activity.objects.all()
    return render(
        request,
        "activities/activity_list.html",
        {"activities": activities},
    )

@api.get(
 "/activities",
 response=list[ActivityOut],
 tags=["Activities"],
)

def activity_api_list(request):

    #trae todos los objetos + un atributo calcudao que cuenta las inscripciones al hacer un join
    activities = Activity.objects.annotate(
        enrolled_count = Count('activity_enrollments')
    )
    payload = serialize_activities(activities)
    # payload = [serialize_activity(activity) for activity in activities]
    return JsonResponse({"data": payload})



@require_GET
def activity_by_id(request,activity_id):
    activity = Activity.objects.filter(id = activity_id)

    if not activity:
           return response_error(  404,"Not Found", "The solicited activity does not exist ")
     
   
    payload = serialize_activity_by_id(activity[0])
    return JsonResponse({"data": payload})


@require_http_methods(["PUT"])
@csrf_exempt
def activity_enrollment_api_put(request, activity_id):
    
    try:
        activity = Activity.objects.get(id = activity_id)
    
    except Activity.DoesNotExist:
        return response_error(404,"Not Found", "The solicited activity does not exist ")

    try:
        participant = Participant.objects.get(id="5fcf2b54-db54-4953-8ea9-eca2756619c6")

    except Participant.DoesNotExist:
        return response_error(404,"Not Found", "The participant does not exist ")
    
    enrollment = Enrollment.new(participant,activity)

    if enrollment[0] is None:
         return response_error(  409,"Conflict", enrollment[1])
   
    payload = serialize_enrollment(enrollment[0])
    
    return JsonResponse({"data": payload})

@require_GET
def activity_enrollment_list(request):

    try:
        enrollments= Enrollment.objects.filter(participant_id= "5fcf2b54-db54-4953-8ea9-eca2756619c6")
    except (Participant.DoesNotExist, ValidationError):
        return response_error(  400,"Bad Request", "The user does not exist ")

    payload = serialize_enrollments(enrollments)

    return JsonResponse({"data": payload})


@require_http_methods(["DELETE"])
@csrf_exempt
def activity_enrollment_api_put(request, activity_id):
    try:

        enrollment = Enrollment.objects.get(participant_id="5fcf2b54-db54-4953-8ea9-eca2756619c6",activity_id=activity_id)
    
    
        enrollment.delete()
    
    except (Enrollment.DoesNotExist,Participant.DoesNotExist, ValidationError):
        return response_error(  400,"Bad Request", "The user or activity does not exist ")
    
    return JsonResponse({},status=204)