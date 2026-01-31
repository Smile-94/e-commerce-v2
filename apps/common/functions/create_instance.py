import logging

from django.db import models

logger = logging.getLogger(__name__)


def create_instance(model: type[models.Model], validated_data: dict) -> models.Model:
    try:
        m2m_data = {}

        # Extract M2M fields
        for field in model._meta.many_to_many:
            if field.name in validated_data:
                m2m_data[field.name] = validated_data.pop(field.name)

        instance = model.objects.create(**validated_data)

        # Set M2M values
        for field_name, value in m2m_data.items():
            getattr(instance, field_name).set(value)

        instance.save()

        return instance
    except Exception as e:
        logger.exception(f"ERROR:------------>> create_instance Error {e}")
        raise e
