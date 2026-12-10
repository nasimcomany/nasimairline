import { useEffect, useState } from "react";

export default function BetaNoticeModal() {
  const [showModal, setShowModal] = useState(false);

  useEffect(() => {
    // const dismissed = sessionStorage.getItem("beta-notice");

    // if (!dismissed) {
    //   setShowModal(true);
    // }
    setShowModal(true);
  }, []);

  const closeModal = () => {
    sessionStorage.setItem("beta-notice", "true");
    setShowModal(false);
  };

  if (!showModal) return null;

  return (
    <div className="fixed inset-0 z-[9999] flex items-center justify-center bg-black/50 backdrop-blur-sm p-4">
      <div className="w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl">

        <div className="mb-4 flex items-center gap-3">
          <div className="rounded-xl bg-amber-100 p-3 text-amber-600">
            <span className="text-2xl">ⓘ</span>
          </div>

          <div>
            <h2 className="text-lg font-bold text-gray-800">
              اطلاعیه مهم
            </h2>
            <span className="text-xs text-amber-600">
              نسخه آزمایشی
            </span>
          </div>
        </div>

        <p className="text-sm leading-7 text-gray-600 text-justify">
          از اینکه از وب‌سایت ما بازدید می‌کنید سپاسگزاریم.
          این وب‌سایت در حال حاضر در نسخه آزمایشی (Beta)
          قرار دارد و ممکن است برخی بخش‌ها یا امکانات آن
          هنوز تکمیل نشده باشند.
          از همراهی و شکیبایی شما سپاسگزاریم.
        </p>

        <button
          onClick={closeModal}
          className="mt-6 w-full rounded-xl bg-blue-600 py-3
          text-sm font-semibold text-white transition hover:bg-blue-700"
        >
          متوجه شدم
        </button>

      </div>
    </div>
  );
}