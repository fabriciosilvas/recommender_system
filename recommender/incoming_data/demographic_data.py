class DemographicData:
    def __init__(self, city: str, country: str, age: int, course: str):
        self.city = city
        self.country = country
        self.age = age
        self.course = course

    def getCity(self):
        return self.city

    def getCountry(self):
        return self.country

    def getAge(self):
        return self.age

    def getCourse(self):
        return self.course

