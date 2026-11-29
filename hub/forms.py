from django import forms
from django.contrib.auth.forms import PasswordChangeForm
from .models import API,Endpoint,Webhook,Incident
from .services.webhooks import EVENTS
class APIForm(forms.ModelForm):
    method=forms.ChoiceField(choices=[(v,v) for v in ['GET','POST','PUT','PATCH','DELETE','HEAD']])
    class Meta:
        model=API
        fields=['name','slug','description','category','version','base_url','path','method','authentication','tags','documentation','rate_limit','free_access']
        widgets={'description':forms.Textarea(attrs={'rows':3}),'documentation':forms.Textarea(attrs={'rows':7})}
    def clean_rate_limit(self):
        value=self.cleaned_data['rate_limit']
        if not 1<=value<=100000: raise forms.ValidationError('Choose 1–100000 requests per minute')
        return value
class EndpointForm(forms.ModelForm):
    method=forms.ChoiceField(choices=[(v,v) for v in ['GET','POST','PUT','PATCH','DELETE','HEAD']])
    class Meta:
        model=Endpoint
        fields=['method','path','summary','parameters','request_schema','response_example']
        widgets={k:forms.Textarea(attrs={'rows':3}) for k in ['parameters','request_schema','response_example']}
class WebhookForm(forms.ModelForm):
    events=forms.MultipleChoiceField(choices=[(v,v) for v in EVENTS],widget=forms.CheckboxSelectMultiple)
    class Meta:
        model=Webhook
        fields=['name','url','events','enabled']
    def clean_url(self):
        from .services.security import destination,DestinationError
        value=self.cleaned_data['url']
        try: destination(value)
        except (ValueError,OSError) as e: raise forms.ValidationError(str(e))
        return value
