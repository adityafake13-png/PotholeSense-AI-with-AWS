# Web dashboard

`index.html` is the latest dashboard HTML available in the project workspace, with the original API Gateway invoke URL replaced by `https://YOUR_API_ID.execute-api.ap-south-1.amazonaws.com` and the private image bucket identifier replaced by a placeholder.

Before hosting, search the HTML for `YOUR_API_ID` and `YOUR_PRIVATE_IMAGE_BUCKET` and configure your own values. Ensure the API Gateway CORS allow-origin matches the website's origin. Do not put AWS secret access keys in browser JavaScript.
