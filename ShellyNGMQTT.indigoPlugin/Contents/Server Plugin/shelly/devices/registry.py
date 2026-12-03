class DeviceRegistry:
    """
    Looks up device classes by Indigo device type ID or Shelly model ID.

    Built from an explicit list of classes (see catalog.DEVICE_CLASSES), so family base
    classes and test fakes are never registered by accident.
    """

    def __init__(self, classes):
        """
        :param classes: The device classes to register.
        :raises TypeError: A class doesn't set its indigo_type_id.
        :raises ValueError: Two classes claim the same type ID or model ID.
        """
        self._by_type_id = {}
        self._by_model = {}
        for cls in classes:
            if not cls.indigo_type_id:
                raise TypeError(f"{cls.__name__} must set indigo_type_id")
            _add_unique(self._by_type_id, cls.indigo_type_id, cls)
            for model in cls.models:
                _add_unique(self._by_model, model, cls)

    def for_type_id(self, type_id):
        """The class for an Indigo device type ID, or None for component and unknown types."""
        return self._by_type_id.get(type_id)

    def for_model(self, model):
        """The class for a Shelly model ID (ex: SNSW-001X16EU), or None when unknown."""
        return self._by_model.get(model)

    def type_ids(self):
        """Every registered Indigo device type ID."""
        return set(self._by_type_id)


def _add_unique(index, key, cls):
    if key in index:
        raise ValueError(f"{cls.__name__} and {index[key].__name__} both claim '{key}'")
    index[key] = cls
