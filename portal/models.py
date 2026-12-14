from django.db import models


class Dataset(models.Model):
    owner = models.CharField(max_length=32, db_index=True)
    name = models.CharField(max_length=255)
    original = models.BinaryField()
    headers = models.JSONField()
    rows = models.JSONField()
    rules = models.JSONField()
    version = models.PositiveIntegerField(default=0)
    created = models.DateTimeField(auto_now_add=True)


class Change(models.Model):
    dataset = models.ForeignKey(Dataset, related_name="changes", on_delete=models.CASCADE)
    row = models.PositiveIntegerField()
    column = models.TextField()
    before = models.TextField()
    after = models.TextField()
    created = models.DateTimeField(auto_now_add=True)
