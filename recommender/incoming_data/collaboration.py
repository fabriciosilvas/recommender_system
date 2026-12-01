class Collaboration:
    def __init__(self, trustor_id: int, trustee_id: int, liked: bool, evaluation: dict[str, int], timestamp: str):
        self.trustor_id = trustor_id
        self.trustee_id = trustee_id
        self.liked = liked
        self.evaluation = evaluation
        self.timestamp = timestamp

    def getTrustor(self):
        return self.trustor_id

    def getTrustee(self):
        return self.trustee_id

    def getLiked(self):
        return self.liked

    def getEvaluation(self):
        return self.evaluation

    def getTimestamp(self):
        return self.timestamp

    def __str__(self):
        return f"{self.trustor_id} {self.trustee_id} {self.liked} {self.evaluation}"

