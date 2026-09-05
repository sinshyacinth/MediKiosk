def merge_clinical_data(existing, new_data):
    """
    Merge newly extracted clinical information into existing clinical data.

    Rules:
    - Dictionaries are merged recursively.
    - Lists are combined without duplicates.
    - None and empty strings are ignored.
    - Existing useful values are not overwritten by empty values.
    """

    if not isinstance(existing, dict):
        existing = {}

    if not isinstance(new_data, dict):
        return existing

    for key, value in new_data.items():

        # ------------------------------------------
        # 1. Dictionary → recursively merge
        # ------------------------------------------
        if isinstance(value, dict):

            if key not in existing or not isinstance(existing[key], dict):
                existing[key] = {}

            existing[key] = merge_clinical_data(
                existing[key],
                value
            )

        # ------------------------------------------
        # 2. List → add new items without duplicates
        # ------------------------------------------
        elif isinstance(value, list):

            if key not in existing or not isinstance(existing[key], list):
                existing[key] = []

            for item in value:
                if item not in existing[key]:
                    existing[key].append(item)

        # ------------------------------------------
        # 3. Normal values
        # ------------------------------------------
        else:

            # Don't replace useful information
            # with null or empty values.
            if value is not None and value != "":
                existing[key] = value

    return existing