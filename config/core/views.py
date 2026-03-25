from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.permissions import IsAuthenticated, AllowAny
from .services import process_image_to_vector
from .models import AdBanner

class ProcessImageView(APIView):
    # Require login for the tool: Change AllowAny to IsAuthenticated when ready to enforce
    permission_classes = [AllowAny] 
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file = request.FILES.get('file')
        if not file or not file.name.lower().endswith('.png'):
            return Response({"error": "Only .png files are supported"}, status=400)

        try:
            input_data = file.read()
            png_base64, svg_content = process_image_to_vector(input_data)

            return Response({
                "status": "success",
                "png_base64": f"data:image/png;base64,{png_base64}",
                "svg_content": svg_content
            })
        except Exception as e:
            return Response({"error": str(e)}, status=500)


class AdBannerView(APIView):
    # Ads should be visible to everyone
    permission_classes = [AllowAny]

    def get(self, request):
        ads = AdBanner.objects.filter(is_active=True)
        # Group ads by location
        ad_data = {
            "header": [ad.adsterra_code for ad in ads if ad.location == 'header'],
            "footer": [ad.adsterra_code for ad in ads if ad.location == 'footer'],
        }
        return Response(ad_data)