const API_BASE_URL = "http://127.0.0.1:5000";

window.onload = function () {
  checkAuth();
  fetchPosts();
};

function checkAuth() {
  const token = localStorage.getItem("token");
  if (token) {
    document.getElementById("auth-section").classList.add("hidden");
    document.getElementById("feed-section").classList.remove("hidden");
    document.getElementById("navbar").classList.remove("hidden");
  } else {
    document.getElementById("auth-section").classList.remove("hidden");
    document.getElementById("feed-section").classList.add("hidden");
    document.getElementById("navbar").classList.add("hidden");
  }
}

async function register() {
  const user = document.getElementById("username").value;
  const pass = document.getElementById("password").value;
  const msgEl = document.getElementById("auth-msg");

  if (!user || !pass) {
    msgEl.style.color = "red";
    msgEl.innerText = "Username and password are required.";
    return;
  }

  try {
    const response = await fetch(`${API_BASE_URL}/register`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: user, password: pass }),
    });
    const data = await response.json();

    if (response.ok) {
      msgEl.style.color = "green";
      msgEl.innerText = "Account created successfully! You can now log in.";
    } else {
      msgEl.style.color = "red";
      
      if (typeof data.error === "string") {
        msgEl.innerText = data.error;
      } else {
        let errors = [];

        for (let field in data.error) {
          errors.push(data.error[field][0]);
        }
        msgEl.innerText = errors.join("\n");
      }
    }
  } catch (error) {
    msgEl.style.color = "red";
    msgEl.innerText = "Server connection error.";
  }
}

async function login() {
  const user = document.getElementById("username").value;
  const pass = document.getElementById("password").value;
  const msgEl = document.getElementById("auth-msg");

  try {
    const response = await fetch(`${API_BASE_URL}/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: user, password: pass }),
    });
    const data = await response.json();

    if (response.ok) {
      localStorage.setItem("token", data.token);
      checkAuth();
      msgEl.innerText = "";
    } else {
      msgEl.style.color = "red";
      msgEl.innerText = data.error;
    }
  } catch (error) {
    msgEl.style.color = "red";
    msgEl.innerText = `${error}`;
  }
}

function logout() {
  localStorage.removeItem("token");
  document.getElementById("username").value = "";
  document.getElementById("password").value = "";
  checkAuth();
}

let currentPage = 1;
const POSTS_LIMIT = 10;

async function fetchPosts(page = 1, append = false) {
  const postsList = document.getElementById("posts-list");

  if (!append) {
    postsList.innerHTML =
      '<p style="text-align:center; color:#65676b;">Loading posts...</p>';
  }

  try {
    const response = await fetch(
      `${API_BASE_URL}/posts?page=${page}&limit=${POSTS_LIMIT}`
    );
    const data = await response.json();

    if (!append) {
      postsList.innerHTML = "";
    }

    const existingLoadBtn = document.getElementById("load-more-btn");
    if (existingLoadBtn) existingLoadBtn.remove();

    if (data.length === 0 && !append) {
      postsList.innerHTML =
        '<div class="card"><p style="text-align:center; color:#65676b;">No posts available yet. Be the first to post!</p></div>';
      return;
    } else if (data.length === 0 && append) {
      return;
    }

    data.forEach((post) => {
      const postDiv = document.createElement("div");

      postDiv.innerHTML = `
        <div class="post-card" style="margin-bottom: 20px; border: 1px solid #ddd; padding: 15px; border-radius: 8px;">
            <div class="post-header">
                <div class="post-top">
                    <span class="post-author" style="font-weight: bold;">User ${
                      post.user_id ? post.user_id : ""
                    }</span>
                    <span class="post-id" style="color: gray; font-size: 12px;">#${
                      post.id
                    }</span>
                </div>
                <div class="post-container" style="display: flex; justify-content: space-between; align-items: center;">
                    <div class="post-time" style="font-size: 12px; color: gray;">${
                      post.created_at
                    }</div>
                    <div class="post-actions">
                        <button class="delete-btn" onclick="deletePost(${
                          post.id
                        })" style="color: red; border: none; background: none; cursor: pointer;">
                            Delete
                        </button>
                    </div>
                </div>
            </div>
            <div class="post-body" style="margin-top: 10px;">
                <h3 class="post-title" style="margin-bottom: 5px;">${
                  post.title
                }</h3>
                <p class="post-text">${post.content}</p>
            </div>
            
            <hr style="border: 0; border-top: 1px solid #eee; margin: 15px 0;">
            
            <div class="comments-section">
                <h4 style="margin-bottom: 10px; font-size: 14px; color: #333;">Comments</h4>
                <div id="comments-container-${
                  post.id
                }" style="max-height: 150px; overflow-y: auto; margin-bottom: 10px;">
                    <p style="font-size: 12px; color: gray;">Loading comments...</p>
                </div>
                
                <div class="add-comment-box" style="display: flex; gap: 10px;">
                    <input type="text" id="comment-input-${
                      post.id
                    }" placeholder="Write a comment..." style="flex: 1; padding: 8px; border: 1px solid #ccc; border-radius: 4px;">
                    <button onclick="addComment(${
                      post.id
                    })" style="padding: 8px 15px; background-color: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer;">Post</button>
                </div>
            </div>
        </div>
      `;
      postsList.appendChild(postDiv);

      loadComments(post.id);
    });

    if (data.length === POSTS_LIMIT) {
      const loadMoreBtn = document.createElement("button");
      loadMoreBtn.id = "load-more-btn";
      loadMoreBtn.innerText = "Load More Posts";
      loadMoreBtn.style =
        "display: block; width: 100%; padding: 10px; margin-top: 20px; background-color: #007bff; color: white; border: none; border-radius: 4px; cursor: pointer; font-weight: bold;";

      loadMoreBtn.onclick = () => {
        currentPage++;
        loadMoreBtn.innerText = "Loading...";
        fetchPosts(currentPage, true);
      };

      postsList.appendChild(loadMoreBtn);
    }
  } catch (error) {
    postsList.innerHTML =
      '<div class="card"><p style="color:red; text-align:center;">Error fetching posts.</p></div>';
  }
}

async function loadComments(postId) {
  const container = document.getElementById(`comments-container-${postId}`);
  try {
    const response = await fetch(`${API_BASE_URL}/posts/${postId}/comments`);
    const comments = await response.json();

    if (response.ok) {
      if (comments.length === 0) {
        container.innerHTML =
          '<p style="font-size: 12px; color: gray;">No comments yet.</p>';
        return;
      }

      container.innerHTML = comments
        .map(
          (c) => `
        <div class="comment" style="background: #f0f2f5; padding: 8px 12px; border-radius: 15px; margin-bottom: 8px; display: inline-block; width: 100%; box-sizing: border-box;">
            <span style="font-weight: bold; font-size: 12px; color: #1c1e21;">User ${c.user_id}: </span>
            <span style="font-size: 13px; color: #1c1e21;">${c.content}</span>
            <div style="font-size: 10px; color: gray; margin-top: 3px;">${c.created_at}</div>
        </div>
      `
        )
        .join("");
    } else {
      container.innerHTML =
        '<p style="color: red; font-size: 12px;">Error loading comments.</p>';
    }
  } catch (error) {
    container.innerHTML =
      '<p style="color: red; font-size: 12px;">Connection error.</p>';
  }
}

async function addComment(postId) {
  const inputEl = document.getElementById(`comment-input-${postId}`);
  const content = inputEl.value.trim();
  const token = localStorage.getItem("token");

  if (!content) {
    alert("Comment cannot be empty!");
    return;
  }

  if (!token) {
    alert("You must be logged in to comment.");
    return;
  }

  try {
    const response = await fetch(`${API_BASE_URL}/posts/${postId}/comments`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ content: content }),
    });

    const data = await response.json();

    if (response.ok) {
      inputEl.value = "";
      loadComments(postId);
    } else {
      alert(data.error || "Failed to add comment.");
    }
  } catch (error) {
    alert("Server connection error.");
  }
}

async function createPost() {
  const title = document.getElementById("post-title").value;
  const content = document.getElementById("post-content").value;
  const msgEl = document.getElementById("post-msg");
  const token = localStorage.getItem("token");

  if (!title || !content) {
    msgEl.style.color = "red";
    msgEl.innerText = "Title and content cannot be empty.";
    return;
  }

  try {
    msgEl.innerText = "Posting...";
    msgEl.style.color = "#65676b";

    const response = await fetch(`${API_BASE_URL}/posts`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ title: title, content: content }),
    });

    const data = await response.json();

    if (response.ok) {
      msgEl.innerText = "";
      document.getElementById("post-title").value = "";
      document.getElementById("post-content").value = "";
      fetchPosts();
    } else {
      msgEl.style.color = "red";
      msgEl.innerText = data.error;
    }
  } catch (error) {
    msgEl.style.color = "red";
    msgEl.innerText = "Server connection error.";
  }
}

async function deletePost(postId) {
  if (!confirm("Are you sure?")) return;

  try {
    const res = await fetch(`${API_BASE_URL}/posts/${postId}`, {
      method: "DELETE",
    });

    const data = await res.json();

    if (res.ok) {
      alert(data.message);
      location.reload();
    } else {
      alert(data.error);
    }
  } catch (err) {
    console.error(err);
    console.log(err);
    alert("Something went wrong");
  }
}
