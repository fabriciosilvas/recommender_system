from incoming_data.demographic_data import DemographicData

class User:
    def __init__(
            self,
            user_id: int,
            interests: list[str],
            demographic_data: DemographicData,
            friends: list[int],
            attributes: dict[str, float],
    ):
        self.user_id = user_id
        self.interests = interests
        self.demographic_data = demographic_data
        self.friends = friends
        self.attributes = attributes

    def getDemographicData(self):
        return self.demographic_data

    def getFriends(self):
        return self.friends

    def getInterests(self):
        return self.interests

    def getUserID(self):
        return self.user_id

    def getAttributes(self):
        return self.attributes

