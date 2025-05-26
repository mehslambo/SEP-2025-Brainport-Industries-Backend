import re
from django.db import IntegrityError
from django.core.exceptions import ValidationError as DjangoValidationError
from rest_framework import serializers

class UniqueConstraintValidatorMixin:
    """
    Mixin that catches UNIQUE (and unique_together) constraint failures on save(),
    figures out which field(s) failed (stripping any table/model prefix),
    and raises a field‐level ValidationError instead of letting DRF return HTTP 500.

    This one is superior to the built-in `UniqueValidator` and `UniqueTogetherValidator`
    because it handles composite UNIQUE constraints and provides more user-friendly error messages.
    """
    # A fallback regex to detect that it’s a UNIQUE failure at all
    _unique_failed_re = re.compile(r'UNIQUE constraint failed:')

    def _handle_unique_error(self, exc):
        msg = str(exc)

        # only handle real UNIQUE failures
        if not self._unique_failed_re.search(msg):
            raise serializers.ValidationError({
                'non_field_errors': ["A database integrity error occurred."]
            })

        # extract all "table.field" occurrences, then grab just the field part
        field_list = re.findall(r'\w+\.(\w+)', msg)
        if not field_list:
            # parsing failed
            raise serializers.ValidationError({
                'non_field_errors': ["A database integrity error occurred."]
            })

        errors = {}
        if len(field_list) == 1:
            field = field_list[0]
            field_obj = self.fields.get(field)
            label = (
                field_obj.label
                or field.replace('_', ' ').capitalize()
            ) if field_obj else field
            # use the model’s own 'unique' message if available
            msg = (
                field_obj.error_messages.get('unique')
                if field_obj and 'unique' in field_obj.error_messages
                else f"{label} must be unique."
            )
            errors[field] = [msg]
        else:
            # for composite UNIQUES, mention the other fields in each error
            human = {
                f: (
                    self.fields[f].label
                    or f.replace('_', ' ').capitalize()
                ) for f in field_list if f in self.fields
            }
            for field in field_list:
                label = human.get(field, field)
                others = [human.get(f, f) for f in field_list if f != field]
                errors[field] = [
                    f"{label} must be unique in combination with {', '.join(others)}."
                ]

        raise serializers.ValidationError(errors)

    def create(self, validated_data):
        try:
            return super().create(validated_data)
        except IntegrityError as e:
            self._handle_unique_error(e)
        except DjangoValidationError as e:
            # this will catch the model-level unique_together error
            if hasattr(e, 'message_dict'):
                raise serializers.ValidationError(e.message_dict)
            else:
                raise serializers.ValidationError({'non_field_errors': e.messages})

    def update(self, instance, validated_data):
        try:
            return super().update(instance, validated_data)
        except IntegrityError as e:
            self._handle_unique_error(e)
        except DjangoValidationError as e:
            # this will catch the model-level unique_together error
            if hasattr(e, 'message_dict'):
                raise serializers.ValidationError(e.message_dict)
            else:
                raise serializers.ValidationError({'non_field_errors': e.messages})