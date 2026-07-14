import pandas as pd
import ast
print("Running file:", __file__)
movies = pd.read_csv("dataset/tmdb_5000_movies.csv")
credits = pd.read_csv("dataset/tmdb_5000_credits.csv")

movies = movies.merge(credits, on="title")

movies = movies[['movie_id',
                 'title',
                 'overview',
                 'genres',
                 'keywords',
                 'cast',
                 'crew']]

print(movies.head())

print("\nMissing Values:")
print(movies.isnull().sum())

movies.dropna(inplace=True)

print("\nDataset Shape After Removing Missing Values:")
print(movies.shape)

print("\nFirst Movie Genres:")
print(movies.iloc[0].genres)

def convert(text):
    L = []
    for i in ast.literal_eval(text):
        L.append(i['name'])
    return L

def convert3(text):
    L = []
    counter = 0
    for i in ast.literal_eval(text):
        if counter != 3:
            L.append(i['name'])
            counter += 1
        else:
            break
    return L

def fetch_director(text):
    L = []
    for i in ast.literal_eval(text):
        if i['job'] == 'Director':
            L.append(i['name'])
            break
    return L

movies['genres'] = movies['genres'].apply(convert)
movies['keywords'] = movies['keywords'].apply(convert)
movies['cast'] = movies['cast'].apply(convert3)
movies['crew'] = movies['crew'].apply(fetch_director)

print("\nDirector:")
print(movies['crew'].head())

print("\nConverted Cast:")
print(movies['cast'].head())

print("\nConverted Keywords:")
print(movies['keywords'].head())

print("\nConverted Genres:")
print(movies['genres'].head())
movies['overview'] = movies['overview'].apply(lambda x: x.split())

print("\nConverted Overview:")
print(movies['overview'].head())

movies['genres'] = movies['genres'].apply(lambda x: [i.replace(" ", "") for i in x])
movies['keywords'] = movies['keywords'].apply(lambda x: [i.replace(" ", "") for i in x])
movies['cast'] = movies['cast'].apply(lambda x: [i.replace(" ", "") for i in x])
movies['crew'] = movies['crew'].apply(lambda x: [i.replace(" ", "") for i in x])

print("\nGenres after removing spaces:")
print(movies['genres'].head())

movies['tags'] = movies['overview'] + movies['genres'] + movies['keywords'] + movies['cast'] + movies['crew']

print("\nTags:")
print(movies['tags'].head())

new_df = movies[['movie_id', 'title', 'tags']] .copy()
print(type(new_df['tags'][0]))
print(new_df['tags'][0][:10])
print("\nNew DataFrame:")

new_df['tags'] = new_df['tags'].apply(lambda x: " ".join(x))

print("\nTags after joining:")
print(new_df['tags'].head())

print("\nLowercase Tags:")
print(new_df['tags'].head())

from nltk.stem.porter import PorterStemmer

ps = PorterStemmer()

def stem(text):
    y = []

    for i in text.split():
        y.append(ps.stem(i))

    return " ".join(y)

new_df['tags'] = new_df['tags'].apply(stem)
print("\nStemmed Tags:")
print(new_df['tags'].head())
from sklearn.feature_extraction.text import CountVectorizer
cv = CountVectorizer(max_features=5000, stop_words='english')

print("\nFirst 5 Tags:")
print(new_df['tags'].head())

print("\nType of first tag:")
print(type(new_df['tags'][0]))

vectors = cv.fit_transform(new_df['tags']).toarray()

print("\nVector Shape:")
print(vectors.shape)
from sklearn.metrics.pairwise import cosine_similarity

similarity = cosine_similarity(vectors)

print("\nSimilarity Matrix Shape:")
print(similarity.shape)
def recommend(movie):
    movie = movie.lower()
    movie_index = new_df[new_df['title'].str.lower() == movie].index

    if len(movie_index) == 0:
        print("Movie not found!")
        return

    movie_index = movie_index[0]

    distances = similarity[movie_index]

    movies_list = sorted(
        list(enumerate(distances)),
        reverse=True,
        key=lambda x: x[1]
    )[1:6]

    print(f"\nMovies similar to '{new_df.iloc[movie_index].title}':\n")

    for i in movies_list:
        print(new_df.iloc[i[0]].title)
        
recommend("Avatar")
import pickle

pickle.dump(new_df, open('movies.pkl', 'wb'))
pickle.dump(similarity, open('similarity.pkl', 'wb'))

print("\nModel saved successfully!")