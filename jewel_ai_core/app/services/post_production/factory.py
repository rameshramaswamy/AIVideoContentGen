from app.services.post_production.providers.shotstack import ShotstackAdapter

class EditorFactory:
    @staticmethod
    def get_editor():
        return ShotstackAdapter()