import uuid

from django.db import models


class Activity(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=160)
    starts_at = models.DateTimeField()
    capacity = models.PositiveIntegerField()

    class Meta:
        ordering = ("starts_at",)
        verbose_name_plural = "activities"

    def __str__(self):
        return self.title

    def calculate_available_slots(self):
         return self.capacity - self.activity_enrollments.all().count()
    
class Participant(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=200)

    class Meta:
            ordering = ("name",)
            verbose_name_plural = "participants"

    def __str__(self):
            return self.name

    

class Enrollment(models.Model):
    #el _id lo coloca Django al hacer el mapeo, participante.participant_enrollments.all()
    participant = models.ForeignKey(Participant, on_delete=models.CASCADE, related_name="participant_enrollments")
    activity = models.ForeignKey(Activity, on_delete=models.CASCADE, related_name="activity_enrollments")
    enrolled_at = models.DateField(auto_now_add=True)

    class Meta:
        constraints = (
            models.UniqueConstraint(
                fields=['participant', 'activity'], 
                name='unique_participant_activity_enrollment'
            ),
        )
        ordering = ("-enrolled_at",)
        verbose_name_plural = "enrollments"
        
    def __str__(self):
            return f"Nombre: {self.participant.name} Actividad: {self.activity.title} Fecha de inscripción: {self.enrolled_at} "

    def enrollment_exists(participant,activity):

        return Enrollment.objects.filter(participant_id=participant.id, activity_id=activity.id).exists()
            

    @classmethod
    def validate(cls,participant,activity):
        errors = []     

        if activity.calculate_available_slots() <= 0 :
            errors.append("There is no room available in this activity")
            return errors

        if cls.enrollment_exists(participant,activity):
             errors.append("You can't enroll twice in the same activity")

        return errors
         
    @classmethod
    def new(cls,participant,activity):
        errors = cls.validate(participant,activity)

        if  errors:
            return None, errors
             
        return Enrollment.objects.create(participant=participant,activity=activity),[]

