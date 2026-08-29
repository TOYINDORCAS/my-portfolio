from main import SessionLocal, ProfileModel, ProjectModel, engine, Base

# Ensure all database tables exist
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Seed Profile Data if not present
    if not db.query(ProfileModel).first():
        profile = ProfileModel(
            name="Toyin Dorcas Aluko",
            first_name="Toyin", 
            roles=[
                "Backend developer",
                "FastAPI Developer",
                "ML engineer",
                "Data Analyst",
                "AI Solution Developer",
            ],
            intro=(
                "I build intelligent applications, analyze data, and develop "
                "modern web solutions using Python, FastAPI, and Machine Learning. "
                "I am passionate about transforming ideas into practical AI-powered "
                "systems that solve real-world problems."
            ),
            email="togunjeminiyi@gmail.com",
            github="https://github.com/TOYINDORCAS",
            linkedin="https://www.linkedin.com/in/toyin-dorcas",
            location="Nigeria",
            about=[
                "I am a Certified Artificial Intelligence and Machine Learning "
                "professional with a strong passion for developing intelligent, "
                "data-driven solutions that address real-world challenges. My "
                "expertise spans machine learning, data analysis, Python "
                "programming, and modern web development using FastAPI.",

                "I enjoy designing and building AI-powered applications that "
                "improve efficiency, automate tasks, and deliver meaningful "
                "insights from data. I am committed to continuous learning and "
                "staying up to date with emerging technologies in artificial "
                "intelligence, machine learning, and software development. My "
                "goal is to create innovative, scalable, and user-friendly "
                "solutions that have a positive impact on businesses and society.",
            ],
            skills={
                "Languages": ["Python", "JavaScript", "SQL"],
                "Backend": ["FastAPI", "Flask", "SQLAlchemy"],
                "ML / NLP": ["PyTorch", "Hugging Face Transformers", "scikit-learn"],
                "Frontend": ["React", "Vite", "Bootstrap"],
                "Infra": ["Docker", "PostgreSQL", "Redis"],
            }
        )
        db.add(profile)

    # Seed Projects if table is empty
    if db.query(ProjectModel).count() == 0:
        p1 = ProjectModel(
            title="Image Generation from Text",
            date="2026",
            description=(
                "An AI application that generates images from text prompts using "
                "the Stable Diffusion model in Google Colab. It helps content creators "
                "produce unique visuals for blogs and social media, and lets "
                "businesses create posters, flyers, and marketing materials quickly."
            ),
            stack=["Stable Diffusion", "PyTorch", "Hugging Face Diffusers", "Transformers", "Google Colab"],
            link="#",
            featured=True,
        )
        p2 = ProjectModel(
            title="AI-Driven Text Humanization",
            date="2026",
            description=(
                "A four-stage NLP pipeline (paraphrasing, grammar correction, "
                "AI-likelihood scoring, semantic similarity) served through a FastAPI backend."
            ),
            stack=["FastAPI", "T5", "GPT-2", "Sentence-Transformers"],
            link="#",
            featured=True,
        )
        p3 = ProjectModel(
            title="K-Means Clustering From Scratch",
            date="2026",
            description=(
                "A from-scratch K-Means++ implementation with manual silhouette "
                "scoring and elbow-method visualization."
            ),
            stack=["Python", "NumPy", "Matplotlib"],
            link="#",
            featured=False,
        )
        db.add_all([p1, p2, p3])

    db.commit()
    print("Database populated successfully!")

except Exception as e:
    db.rollback()
    print(f"An error occurred while seeding the database: {e}")

finally:
    db.close()