from django import forms
from .models import Pet


class PetForm(forms.ModelForm):
    class Meta:
        model = Pet
        fields = [
            "name",
            "age",
            "breed",
            "size",
            "energy_level",
            "good_with_kids",
            "good_with_cats",
            "good_with_dogs",
            "location",
            "description",
            "photo",
            "contact_name",
            "contact_email",
            "contact_phone",
        ]
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "good_with_kids": forms.CheckboxInput(),
            "good_with_cats": forms.CheckboxInput(),
            "good_with_dogs": forms.CheckboxInput(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        placeholders = {
            "name": "Pet name",
            "age": "Age (years)",
            "breed": "Breed (e.g., Golden Retriever)",
            "location": "City, State",
            "description": "Tell us about the pet's personality and story",
            "contact_name": "Your name",
            "contact_email": "you@example.com",
            "contact_phone": "Optional phone",
        }
        for name, field in self.fields.items():
            css = field.widget.attrs.get("class", "")
            # File inputs and checkboxes keep their styling
            if name in ["photo", "good_with_kids", "good_with_cats", "good_with_dogs"]:
                if name == "photo":
                    field.widget.attrs["class"] = (
                        css + " form-control").strip()
                else:
                    field.widget.attrs["class"] = (
                        css + " form-check-input").strip()
            else:
                field.widget.attrs["class"] = (css + " form-control").strip()
            if name in placeholders:
                field.widget.attrs.setdefault(
                    "placeholder", placeholders[name])
