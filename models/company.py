class Company:
    def __init__(self, company_id, name, location, established_year=None, website=None):
        self.company_id = company_id
        self.name = name
        self.location = location
        self.established_year = established_year
        self.website = website

    def __repr__(self):
        return f"Company({self.company_id}, {self.name}, {self.location})"