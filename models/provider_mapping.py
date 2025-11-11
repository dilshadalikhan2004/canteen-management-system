from django.db import models

class Provider(models.Model):
    name = models.CharField(max_length=255)
    # other fields for the Provider

class CompanyRegion(models.Model):
    name = models.CharField(max_length=255)
    # other fields for the CompanyRegion

class ProviderMapping(models.Model):
    provider = models.ForeignKey(Provider, on_delete=models.CASCADE)
    company_region = models.ForeignKey(CompanyRegion, on_delete=models.CASCADE)

    class Meta:
        unique_together = ('provider', 'company_region')
