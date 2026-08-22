from django.utils import timezone

def serialize_activity(activity):
   
    return {
        "id": activity.id,
        "title": activity.title,
        "starts_at":  timezone.localtime(activity.starts_at).isoformat(),
        "capacity": activity.capacity,
        "available_slots": activity.capacity - activity.enrolled_count  ,
    }

def serialize_activities(activities):
    return [serialize_activity(activity) for activity in activities]

def serialize_activity_by_id(activity):
   
    return {
        "id": activity.id,
        "title": activity.title,
        "capacity": activity.capacity,
        "available_slots": activity.calculate_available_slots()  ,
    }

def serialize_enrollment(enrollment):
   
    return {
        "activity_id": enrollment.activity_id,
        "participant_id": enrollment.participant_id,
        "enrolled_at": enrollment.enrolled_at
    }

def serialize_enrollments(enrollments):
    return [serialize_enrollment(enrollment) for enrollment in enrollments]
