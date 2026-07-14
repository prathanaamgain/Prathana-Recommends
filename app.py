from flask import Flask, render_template, request
import pickle
import requests
app = Flask(__name__)

movies = pickle.load(open('movies.pkl', 'rb'))
similarity = pickle.load(open('similarity.pkl', 'rb'))
TMDB_TOKEN = "eyJhbGciOiJIUzI1NiJ9.eyJhdWQiOiJkYTJhZDg5MjhkOWZmYTQyNzkxOWEwMmI3M2M5NjI4NSIsIm5iZiI6MTc4Mzk2ODE0Ni43NzMsInN1YiI6IjZhNTUzMTkyM2FkMjc5YzFmODYxM2Y5ZiIsInNjb3BlcyI6WyJhcGlfcmVhZCJdLCJ2ZXJzaW9uIjoxfQ.SUIX0eL_HNrV7zLMHZSpDUoJgwO01wL2S3Ds_7ueI7g"

headers = {
    "accept": "application/json",
    "Authorization": f"Bearer {TMDB_TOKEN}"
}
def fetch_poster(movie_name):
    url = "https://api.themoviedb.org/3/search/movie"

    response = requests.get(
        url,
        headers=headers,
        params={"query": movie_name}
    )

    data = response.json()

    if data.get("results"):
        poster_path = data["results"][0].get("poster_path")

        if poster_path:
            return "https://image.tmdb.org/t/p/w500" + poster_path

    return None
@app.route('/')
def home():
    return render_template("index.html")

@app.route('/recommend', methods=['POST'])
def recommend_movie():
    movie = request.form['movie']

    movie = movie.lower()

    movie_index = movies[movies['title'].str.lower() == movie].index

    if len(movie_index) == 0:
        return "<h2>Movie not found!</h2><br><a href='/'>Go Back</a>"

    movie_index = movie_index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    recommendations = []

    for i in movies_list:
        movie_title = movies.iloc[i[0]].title
        poster = fetch_poster(movie_title)

        recommendations.append({
            "title": movie_title,
            "poster": poster
        })

    return render_template("index.html", recommendations=recommendations)
if __name__ == '__main__':
    app.run(debug=True)